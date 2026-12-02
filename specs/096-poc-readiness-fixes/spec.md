# Feature Specification: PoC-readiness fixes before the formula-maker pilot

**Feature Branch**: `fix/96-poc-readiness-fixes`

**Created**: 2026-12-02

**Status**: Draft

**Input**: Issue #96. The PoC-readiness review of core (vault task F1.15, `develop` @ `be8d7b5`)
classed nine findings as fix-before-PoC (vault task F1.19): each would stop or mislead an agent
in the first sessions of the formula-maker pilot, or lets CI pass what a rule forbids. Cites
FR-04, FR-12, FR-22, NFR-08, NFR-09; ADR-0002, ADR-0006, ADR-0019, ADR-0023, ADR-0033.

## Clarifications

### Session 2026-12-02 (maintainer, triage of F1.15 and task brief)

- Q: Which findings, in how many pull requests? → A: C-1, C-3 / E-2, E-1, B-1, B-5, D-1, D-2,
  D-5 and C-4, in one pull request. The review process (ADR-0041, #91), the work item types
  (C-5, D-3, D-4) and the fix-during-PoC findings (B-3, B-4, B-6, …) are out of scope.
- Q: How are core IDs cited in skills a product receives? → A: With the prefix `core`
  (`core FR-21`, `core ADR-0034`), checked in CI.
- Q: Where does the contract start? → A: At P3 (`af-derive-model`); stages P1–P2 have mocks and
  no contract. The stage exception goes into principle VI of the product constitution.
- Q: A `sync/` head branch skips three checks, and product sync (F2.3) does not exist yet. What
  changes? → A: No check skips a `sync/` branch until F2.3; the branch script no longer offers the
  type `sync`; ADR-0019 gets a note that F2.3 brings the skip back only for a diff limited to
  managed files.
- Q: The `pre-push` hook enabled by `factory init` refuses the first push of `develop` and
  `main`. How does bootstrap get past it? → A: The hook lets a push **create** `develop` or `main`
  on a remote that does not have them yet; updates and deletions stay refused. Claude Code's
  deny rules for agents stay.

### Session 2026-12-02 (maintainer, after review round 1)

- Q: Both decisions change accepted rules (ADR-0019, ADR-0031; ADR-0002 and GR-GIT-004),
  and constitution VII forbids rewriting an ADR. How are they recorded? → A: One new
  ADR-0042 (`proposed`) in this pull request, which refines ADR-0002, ADR-0019 and ADR-0031;
  GR-GIT-004 names the bootstrap exception; the pull request merges after the maintainer
  accepts ADR-0042.

## User Scenarios & Testing *(mandatory)*

### User Story 1 - The router never loops and agrees with CI (Priority: P1)

An agent in a product follows the router (`af-factory`, `scripts/factory_status.py`). After
`af-intake` archives a file, the router moves on; a feature directory that CI accepts is the
feature the router reads; a directory CI will reject shows up as a gate before the pull request;
and `af-pr` judges review coverage as CI does.

**Why this priority**: the pilot is led by the router; a loop or a contradiction with CI costs a
session and a maintainer intervention (PoC metrics M1, M2, M6).

**Independent Test**: unit tests of `archive.py` and `factory_status.py` on temporary
repositories.

**Acceptance Scenarios**:

1. **Given** a file in `docs/sources/incoming/`, **When** `archive.py` archives it, **Then** the
   file is gone from `incoming/`, the JSON result says so, and the router no longer reports the
   gate `incoming-sources`.
2. **Given** a file whose SHA-256 is already in the register, **When** `archive.py` runs, **Then**
   it refuses, names the registered citation and writes nothing.
3. **Given** branch `feat/12-y` that adds `specs/011-y` (a name CI does not compare with the
   issue), **When** the router runs, **Then** the feature is `specs/011-y`, not step `specify`.
4. **Given** a new spec directory whose `spec.md` has no `## Sources` section, or two new spec
   directories, **When** the router runs, **Then** the gate `spec-artefacts` reports the problem
   CI `Spec artefacts` would report.
5. **Given** a review round followed only by a merge of the base, **When** `af-pr` checks
   coverage, **Then** it uses the router's `covers_head` and asks for no new round.

---

### User Story 2 - A new product reaches its first pull request without improvising (Priority: P1)

The maintainer runs `factory init`, then follows one runbook in the product: first commit on
`develop`, `main` from the same commit, the GitHub repository, its settings and the first push.

**Why this priority**: without it the first PoC session ends in infrastructure (C-3, E-2).

**Independent Test**: `test_pre_push.sh`, `factory init` smoke, router test on a repository
without commits.

**Acceptance Scenarios**:

1. **Given** a remote without `develop`, **When** `develop` and `main` are pushed for the first
   time, **Then** `pre-push` lets the creation through; a later push to either is refused.
2. **Given** a product without a commit or without the remote `origin`, **When** the router runs,
   **Then** the step is `bootstrap` and `next` names the runbook.
3. **Given** a finished `factory init`, **When** it prints its result, **Then** the next step
   names the runbook in the product.

---

### User Story 3 - No branch name turns off the full path (Priority: P1)

A `sync/` branch gets the same checks as any branch into `develop`, and the branch script does
not create one.

**Independent Test**: tests of the three checks with a `sync/` head and the branch script test.

**Acceptance Scenarios**:

1. **Given** a `sync/x` head that changes a script without a spec, **When** CI `Spec artefacts`,
   `Review record` and `Catalogue` run, **Then** they check it as for `feat/` and fail.
2. **Given** `create-feature-branch.sh --type sync`, **Then** it refuses the type.

---

### User Story 4 - Citations in a product point at the right document (Priority: P2)

An agent in a product reads a skill that cites a requirement, an ADR or a spec of core and sees
that it is core's, not the product's; numbers that came from the design vault are core numbers;
the ADRs an agent reads first do not state superseded rules as current.

**Independent Test**: the new check over `skills/` and `agents/`; `grep` of the five vault numbers.

**Acceptance Scenarios**:

1. **Given** a distributed skill or agent, **When** the check runs, **Then** every `FR-NN`,
   `NFR-NN`, `ADR-NNNN` and `spec NNN` outside code spans and fenced blocks is preceded by
   `core`, and no constitution principle is cited by number.
2. **Given** the product profile template, `factory_init.py`, core's profile and
   `check_doc_ids.py`, **Then** they cite ADR-0011 (product profile), ADR-0014 (install from HEAD)
   and ADR-0007 (document format).
3. **Given** ADR-0006 and ADR-0001, **Then** their notes name the accepted decisions that replace
   or refine their rules (ADR-0034 accepted; commitlint → ADR-0018; and so on).

---

### User Story 5 - The contract starts at P3 (Priority: P2)

At P1 the agent builds the prototype on mocks; no plan or constitution text asks for
`contracts/openapi.yaml` before `af-derive-model` at P3.

**Independent Test**: `grep` of the react plan template, `af-prototype` and the constitution
template; template smoke.

**Acceptance Scenarios**:

1. **Given** the react plan template, **When** a P1 story plans its API, **Then** it is told that
   mocks are not a contract and that the contract starts at P3.
2. **Given** the product constitution template, **Then** principle VI names the stage exception
   and its version is bumped.

### Edge Cases

- A file archived from outside `docs/sources/` (a path on the agent's disk) is not deleted.
- A new version (`--new-version-of`) of a file identical to a registered version is refused like
  any duplicate.
- The router sees new spec directories in the working tree (files just written) as well as the
  committed ones; CI sees only the committed ones.
- Products created before this change keep their copies until product sync (F2.3); the pilot
  product is created after the merge.
- Core's own profile and generated `.claude/` copies change with the sources.

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001** (C-1): `archive.py` MUST delete the archived file when it lies under
  `docs/sources/incoming/` and report the deletion in its JSON; it MUST refuse a file whose
  SHA-256 is already in the register; `af-intake` MUST describe both.
- **FR-002** (B-1): the router MUST take as the feature the new spec directories CI sees plus the
  new ones in the working tree, whatever their name, and MUST report through gate `spec-artefacts`
  every problem CI `Spec artefacts` reports for them (missing artefacts, Sources, more than one
  directory), using one shared function.
- **FR-003** (B-5): `af-pr` MUST take review coverage from the router (`feature.review.covers_head`)
  instead of restating the rule.
- **FR-004** (C-3, E-2): core MUST ship a bootstrap runbook to every product (template), the
  router MUST report step `bootstrap` for a product without a commit or without `origin`, and
  `factory_init.py` MUST name the runbook.
- **FR-005** (E-2): `pre-push` MUST allow creating `develop` or `main` on a remote that lacks them
  and MUST still refuse updating or deleting them; ADR-0042 and GR-GIT-004 MUST record this
  exception, and the runbook's first commit MUST carry a bootstrap issue number (GR-GIT-001).
- **FR-006** (E-1): CI `Spec artefacts`, `Review record` and `Catalogue` MUST NOT skip a `sync/`
  head; the branch script and its command MUST NOT offer type `sync`; ADR-0042 MUST record the
  decision and ADR-0019 and ADR-0031 MUST link to it.
- **FR-007** (D-1): every skill and agent source MUST cite core requirements, ADRs and specs with
  the prefix `core` and constitution principles by name; a CI check MUST enforce it outside code
  spans and fenced blocks.
- **FR-008** (D-2): the five vault ADR numbers MUST be replaced with core numbers.
- **FR-009** (D-5): ADR-0006 and ADR-0001 MUST note the later decisions that replace their rules,
  without rewriting the decisions.
- **FR-010** (C-4): the react plan template, `af-prototype` and principle VI of the product
  constitution template MUST say that P1–P2 have no contract and that it starts at P3.

## Success Criteria *(mandatory)*

- **SC-001**: every acceptance scenario has a test, a check or a `grep` that passes; every check
  in `AGENTS.md` passes and CI is green.
- **SC-002**: a product made by `factory init` after the merge contains the runbook, the new hook,
  the router and checks with the fixes, and no unqualified core ID in its skills.

## Assumptions

- ADR-0041 (review process) is implemented separately (#91); this change touches
  `check_review_record.py` only to remove the `sync/` skip.
- Leaks of the pilot's answers in skill examples (C-2) are a separate pull request (vault F1.16).
- The `sync` branch type stays in the router and the docs that describe F2.3; only its skip and
  its creation by the script go.

## Sources *(mandatory)*

| Source | Version / date | Used for |
|---|---|---|
| Issue #96 | 2026-12-02 | scope |
| Vault review "Review PoC-readiness core 2026-12-02" (F1.15), findings C-1, C-3, C-4, E-1, E-2, B-1, B-5, D-1, D-2, D-5 | 2026-12-02 | defects, evidence, fixes |
| Maintainer decisions on E-1 and the first push (vault F1.19 session) | 2026-12-02 | Clarifications |
| ADR-0019, ADR-0002, ADR-0033 | accepted | rules changed or applied |
