# Feature Specification: Core runs the managed review.yml (#554)

**Feature Branch**: `feat/554-managed-review`

**Created**: 2026-12-10

**Status**: Draft

**Input**: Task #554, roadmap item T-80 of epic E8 (#414). Core's `.github/workflows/review.yml`
becomes a managed copy of `stacks/common/managed/review.yml` through the core-only profile key
`managed-copies:` (ADR-0098, T-71), so core runs the same review gate products run and a defect in
it shows in core before a release. `factory sync` writes the copy byte for byte, `factory sync
--check` passes, and the review gate runs green on the pull request that switches it. `ci.yml`
stays core's own.

## Clarifications

### Session 2026-12-10 (the maintainer, T-80 grilling)

Facts found while grounding: core's `review.yml` differs from the managed one in its header, in the
`core ADR-` prefixes of its comments, and in how it runs the checks: the managed steps run
`check_roadmap.py`, `check_review_record.py` and `review_summary.py` from a copy in the runner's
temporary directory, with `sync_exemption.py` as it is at the merge base (ADR-0064), while core runs
`scripts/ci/*` in place. Running from a copy breaks one lookup: `check_review_record.py` looks for
the register merge driver `merge_registers.py` beside its own parent directory, which in the copy is
the temporary directory, where it does not exist. Without the driver, a merge after the reviewed
commit whose register rows the driver merged cleanly (a merge train update, ADR-0071) is re-merged
with git's text merge and reported as "resolves conflicts", and `Review record` fails. Products have
this defect today (they carry `merge=register` through the generated `.gitattributes` block and a
managed `scripts/merge_registers.py`); core would get it by switching. No other check the workflow
copies imports a sibling it does not copy or resolves a path from its own location. Core's head
branches never match `sync/<n>-core-vX.Y.Z`, so the merge-base sync exemption exempts nothing in core.

- Q: Fix the register-driver lookup in T-80? → A: yes, in the common layer, with a regression test;
  the issue asks that core-only differences be resolved in the common layer, and without the fix the
  switch would break core's own gate.
- Q: How? → A: `check_review_record.py` looks for `scripts/merge_registers.py` in the root of the
  repository it checks, not beside its own file: the head's copy, like the check itself; the
  workflow does not change for it.
- Q: The header and the `core ADR-` prefixes of the managed file? → A: unchanged; ADR-0098 accepts
  them in core's copies, and `tracker-sync.yml` has the same header.
- Q: The pull request title's type? → A: `fix:`; products see only the `Review record` fix, and
  core's switch is internal.

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Core runs the review gate products run (Priority: P1)

A maintainer opens a pull request into `develop` of core. The jobs `Review record` and
`Review summary` that check it are those every product runs, generated from the managed source;
a contributor who changes the managed source sees the change act on their own pull request.

**Why this priority**: it is T-80's purpose: a defect in the products' review gate shows in core
first.

**Independent Test**: core's `.github/workflows/review.yml` equals `stacks/common/managed/review.yml`
byte for byte; `factory sync --check` passes; a one-byte change in either file makes it fail, naming
the managed source.

**Acceptance Scenarios**:

1. **Given** core's profile lists `.github/workflows/review.yml` under `managed-copies:`, **When**
   `factory sync --check` runs, **Then** it passes, and core's file equals the managed file.
2. **Given** a hand edit of core's `review.yml`, **When** `factory sync --check` runs, **Then** it
   fails and names the managed source; **When** `factory sync` runs, **Then** the copy is restored.
3. **Given** the pull request that switches core, **When** its review gate runs, **Then** `Review
   record` and `Review summary` pass on its head.

---

### User Story 2 - A train update merge does not fail the review record (Priority: P1)

The merge train updates a reviewed branch with `develop`; the register driver merges rows of the
registers or the roadmap that both sides added. The review record, run from a copy of the check as
the managed workflow runs it, verifies that merge with the same driver and accepts it.

**Why this priority**: a user-visible defect of products' gate today, and core's gate after the
switch without it.

**Independent Test**: a repository where a merge after the reviewed commit is clean only with the
register driver; the review check, run from a copy outside the repository, accepts it; without the
driver it would report "resolves conflicts".

**Acceptance Scenarios**:

1. **Given** a check copied outside the repository and the repository's `scripts/merge_registers.py`,
   **When** it verifies a merge after the reviewed commit, **Then** it uses that driver.
2. **Given** a repository without `scripts/merge_registers.py`, **When** the check verifies a merge,
   **Then** it uses git's text merge, as today.
3. **Given** the check run in place (`scripts/ci/`), **When** it verifies a merge, **Then** it finds
   the same driver as before.

---

### User Story 3 - The docs and the roadmap follow (Priority: P2)

A contributor reads `AGENTS.md`, `docs/structure.md`, `docs/tech.md` or the self-install recovery
runbook and learns that core's `review.yml` is generated: edit the managed source and run
`factory sync`. The roadmap row T-80 names #554 and is `done`.

**Why this priority**: the files that must not be edited by hand are listed in `AGENTS.md`.

**Independent Test**: read the changed docs; `check_doc_ids.py` and `check_roadmap.py` pass.

**Acceptance Scenarios**:

1. **Given** the docs, **When** a contributor looks up core's `review.yml`, **Then** they read that it
   is a managed copy generated by `factory sync`.

### Edge Cases

- The check runs outside any git work tree, or the repository has no `scripts/merge_registers.py`:
  no driver, git's text merge, as today.
- The check runs from `scripts/ci/` of core or of a product: the driver found is the same file as
  before the change.
- A pull request that changes `merge_registers.py`: the check uses the head's driver, as it uses the
  head's check (no new trust boundary).
- The merge-base sync exemption in core: core's branches are never sync branches, so nothing is
  exempt; the result equals today's.
- The checks that guard core's `review.yml` by name (CI's grep for `Review summary` and the rule-6
  call, the tests of the workflow's jobs) keep passing on the managed text.
- The Jira guard: `review.yml` calls no tracker, so it stays scanned like every workflow of core.

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: Core's profile MUST list `.github/workflows/review.yml` under `managed-copies:`,
  after `.github/workflows/tracker-sync.yml`, and nothing else new.
- **FR-002**: Core's `.github/workflows/review.yml` MUST equal `stacks/common/managed/review.yml`
  byte for byte, written by `factory sync`; `factory sync --check` MUST pass.
- **FR-003**: `check_review_record.py` MUST find the register merge driver at
  `scripts/merge_registers.py` of the repository it checks (its work tree's root), wherever the
  check itself lies; when that file does not exist it MUST verify merges with git's text merge.
- **FR-004**: A regression test MUST run the review check from a copy outside the repository on a
  merge that is clean only with the register driver, and MUST fail before FR-003.
- **FR-005**: The managed `review.yml` MUST NOT change; `ci.yml` and `tracker-sync.yml` MUST NOT
  change.
- **FR-006**: The tests that pin core's profile and the tests and CI guards that read core's
  `review.yml` MUST pass with the managed text; a test that compared core's and the managed file as
  two different texts MUST be reduced where the files are now one.
- **FR-007**: `AGENTS.md`, `docs/structure.md`, `docs/tech.md`, `docs/runbooks/self-install-recovery.md`
  and the profile's comment MUST name `review.yml` as a managed copy of core.
- **FR-008**: The roadmap row T-80 MUST name #554 and be `done`.
- **FR-009**: Products MUST receive only the fix of FR-003 (a managed script); the change MUST NOT be
  breaking for them (ADR-0074).

### Key Entities

- **Managed copy**: a file of core at a `to` path listed in `managed-copies:`, generated by `factory
  sync` from the entry's `from` (ADR-0098).
- **Register merge driver**: `scripts/merge_registers.py`, which merges register and roadmap tables
  row by row by ID (`merge=register`, #360).

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: 0 bytes differ between core's `review.yml` and its managed source after `factory sync`.
- **SC-002**: The regression test of FR-004 fails on the code before the change and passes after it.
- **SC-003**: `Review record` and `Review summary` pass on the head of the pull request that
  switches core.
- **SC-004**: Every check of `AGENTS.md` that this change touches passes.

## Assumptions

- ADR-0098 and the generator of `managed-copies:` (T-71, #507) are on `develop`.
- A `pull_request` workflow runs as it is on the head, so the switching pull request runs the
  managed `review.yml` itself; `ci_scope.py` comes from the base branch in both variants.
- No new ADR or requirement: ADR-0098 already decides that core's `review.yml` follows in a Task.

## Sources *(mandatory)*

**Jira**: –

| Source | Reference | Used for |
|---|---|---|
| #554 | issue body, 2026-12-10 | scope, decisions and acceptance of T-80 |
| #414 | epic E8 | the parent epic |
| T-71 | #507, spec 507 | the profile key `managed-copies:` this item uses |
| ADR-0098 | Decision Outcome, rule 5 | core's managed copies; `review.yml` in a Task of its own |
| ADR-0014 | Decision Outcome | core installs its own process from HEAD |
| ADR-0021 | Decision Outcome | managed files reach products through product sync |
| ADR-0030 | Decision Outcome | the review record |
| ADR-0041 | Decision Outcome | the review workflow and its comment |
| ADR-0061 | rule 6 | the skip of an unchanged description edit |
| ADR-0064 | Decision Outcome | the sync exemption at the merge base |
| ADR-0065 | Decision Outcome | the process rules beside the checks |
| ADR-0071 | Decision Outcome | merges after the reviewed commit |
| ADR-0074 | Decision Outcome | whether the change is breaking for products |
| FR-44 | `docs/requirements/requirements.md` | `factory sync` generates core's files and CI fails on a difference |
| FR-47 | `docs/requirements/requirements.md` | rule 12 of `check_roadmap.py` in `Review record` |
| FR-48 | `docs/requirements/requirements.md` | the review gate |
