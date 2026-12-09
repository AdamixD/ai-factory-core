# Feature Specification: Document IDs on merged specs (#388)

**Feature Branch**: `fix/388-doc-ids-merged-specs`

**Created**: 2026-12-09

**Status**: Draft

**Input**: Bug #388 from the pilot formula-maker. Its sync pull request to core v0.3.1
(AdamixD/ai-factory-formula-maker#62) fails CI `Document IDs`:
`specs/038-unstable-limits-e2e/spec.md:76 cites ADR-0037 in Sources, which does not exist`. The
product's spec 038 was merged before #354 reached the product and cites the core ADR as
`ADR-0037 (ai-factory-core)`. The product cannot correct it, because spec directories on the merge
base are immutable (`check_spec_artifacts.py`, constitution II, NFR-10), so every pull request of
the product is red. Defect of FR-06 as spec 354 (T-24) extends it: FR-009 of spec 354 checks what a
spec cites when it is written. Released as v0.3.2.

## Clarifications

### Session 2026-12-09 (triage; the coordinating session recommended the variant)

- Q: Is this a defect or a requirements change? → A: Defect. Spec 354 FR-009 checks the Sources IDs
  a spec cites. Applied to specs that are already merged, it fails pull requests that cannot correct
  them, which breaks every product whose history predates #354 (NFR-10, constitution II).
- Q: fix or hotfix? → A: fix: `develop`, then the patch release v0.3.2 from `develop` (as v0.3.1).
  Products get it with their next sync pull request, which the new check lets through.
- Q: Which variant? → A: Both parts of the coordinator's recommendation:
  1. With a base, the check judges the Sources IDs only of the specs whose `spec.md` is new or
     changed against the merge base, the same rule `Spec artefacts` uses for spec directories.
     A merged spec was judged by the check of its own pull request (or predates the check) and
     cannot change, so judging it again can only fail pull requests that cannot fix it.
  2. `<ID> (ai-factory-core)` is another repository's ID, like `core <ID>` and `vault:<ID>`: it is
     how products already write core IDs (formula-maker spec 038), and a new spec may keep writing
     it.

  Alternatives rejected:
  - The suffix alone: it fixes spec 038, but a merged spec with a bare core ID, or with an ID the
    product later withdrew by mistake, would keep every pull request red with no fix in the
    product.
  - Skipping the Sources IDs in products, or a warning only: new specs would lose the check.
  - A product allowlist of known exceptions: a new file every affected product must edit by hand
    for specs it cannot change anyway.
  - Specs older than #354 by date or number: specs carry no reliable date, and spec numbers are
    issue numbers, not a timeline.
- Q: What does the check judge without a base? → A: Every spec, as in v0.3.1: a plain local run
  and the template smoke stay strict. An empty or all-zero base (a dispatch, the push that creates
  a branch) means the same.
- Q: Which base does CI pass? → A: A spec is judged by the pull request that writes it: a pull
  request passes `origin/<base branch>`, with the full history checked out. The release pull
  request (head `develop`, into `main`) and pushes to `develop` or `main` write no spec of their own
  (the merge train merges only a head that contains the base tip with green checks, GR-GIT-005), so
  they pass `HEAD` and judge none. Judging them against `main` would fail a release that carries a
  merged spec from before #354.
- Q: Which suffix exactly? → A: ` (ai-factory-core)` right after the ID. A general `(<anything>)`
  would let a typo such as `ADR-0099 (draft)` pass.
- Q: Is the change breaking (ADR-0074)? → A: No: the check only gets more lenient, and products
  change nothing. It is signal W1 (a managed workflow and a managed check change).

## User Scenarios & Testing *(mandatory)*

### User Story 1 - A product's pull request is not failed by a merged spec (Priority: P1)

A product whose merged specs cite IDs the product does not have (a core ADR before #354) opens a
pull request, the sync pull request included. CI `Document IDs` judges only the specs the pull
request adds or changes, and passes.

**Why this priority**: every pull request of formula-maker, the sync to v0.3.1 included, is red,
and the product cannot fix it.

**Independent Test**: `scripts/tests/test_check_doc_ids.py`, on a temporary git repository.

**Acceptance Scenarios**:

1. **Given** a spec on the merge base whose Sources cite `ADR-0037` that the repository does not
   have, **When** the check runs with that base on a head that does not change the spec, **Then**
   it passes.
2. **Given** a spec the head adds (committed, uncommitted or untracked) whose Sources cite an ID
   that does not exist, **When** the check runs with a base, **Then** it fails and names the ID.
3. **Given** a merged spec the head changes, with an unknown ID in Sources, **When** the check runs
   with a base, **Then** it fails.
4. **Given** no base, an empty base or an all-zero base, **When** the check runs, **Then** it
   judges every spec, as before.
5. **Given** a base git does not know, **When** the check runs, **Then** it exits 2 and names the
   git command.

### User Story 2 - A core ID written with the repository suffix passes (Priority: P1)

A spec's Sources table cites `ADR-0037 (ai-factory-core)`. The check treats it as another
repository's ID.

**Independent Test**: `scripts/tests/test_check_doc_ids.py`.

**Acceptance Scenarios**:

1. **Given** a Sources row `| ADR-0037 (ai-factory-core) | … |` (formula-maker spec 038, line 76),
   **When** the check judges the spec, **Then** it passes.
2. **Given** a Sources row `| ADR-0099 (draft) | … |` with no ADR-0099, **When** the check judges the
   spec, **Then** it fails.

### Edge Cases

- A spec deleted by the head: nothing to judge.
- A spec renamed by the head: judged at its new path (`--no-renames`).
- The ADR, requirement and change request checks do not depend on the base.

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: With `--base REV`, `scripts/ci/check_doc_ids.py` MUST judge the Sources IDs only of
  the specs whose `spec.md` is new or differs from the merge base of `REV` and `HEAD` (committed,
  uncommitted or untracked).
- **FR-002**: Without `--base`, or with an empty or all-zero `REV`, it MUST judge every spec.
- **FR-003**: It MUST skip an ID followed by ` (ai-factory-core)` in a Sources table, as it skips
  `core <ID>` and `vault:<ID>`.
- **FR-004**: A git failure (an unknown `REV`, no repository) MUST exit 2 and name the git command.
- **FR-005**: CI `Document IDs` of core and the managed product CI MUST check out the full history
  and pass the base: `origin/<base branch>` for a pull request, `HEAD` (no spec judged) for the
  release pull request (head `develop`), a push or a dispatch.
- **FR-006**: The module docstring, `docs/tech.md`, the register's note in
  `docs/requirements/requirements.md` and the `Checks` lines of `AGENTS.md`, the template's
  `AGENTS.md` and `docs/tech.md` MUST say how the check judges Sources IDs.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: The new tests fail on `develop` (`7ce7c7c`) and pass after the fix.
- **SC-002**: A copy of formula-maker's spec 038 passes the fixed check, with and without a base.
- **SC-003**: Every core check of `AGENTS.md` passes (except the gitleaks configuration test, which
  needs a local gitleaks), the init smoke and the template smoke of `react` included.

## Assumptions

- The change is not breaking (ADR-0074): the check only gets more lenient; the managed workflow and
  check change (signal W1), and products need no change.
- `actions/checkout` with `fetch-depth: 0` fetches every branch, so `origin/<base branch>` exists in
  the job, and its checkout of a pull request (the merge ref) has the base branch tip as its merge
  base.

## Sources *(mandatory)*

| Source | Reference | Used for |
|---|---|---|
| #388 | Bug, 2026-12-09 | the report, cause, scope |
| https://github.com/AdamixD/ai-factory-formula-maker/actions/runs/48244770045 | formula-maker#62, `Document IDs` | the failure |
| `specs/354-adr-fr-checks/spec.md` | FR-009, US2 scenario 7 | the check the defect is in |
| FR-06 | `docs/requirements/requirements.md` | the register and its validation |
| NFR-10 | `docs/requirements/requirements.md` | spec directories on the merge base are immutable |
| ADR-0027 | accepted | the Sources section of a spec |
| ADR-0074 | accepted | the breaking-change self-assessment |
| ADR-0002 | accepted | the merge train: a merged head contains the base tip, checks green |
