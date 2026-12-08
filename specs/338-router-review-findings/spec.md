# Feature Specification: Deferred review findings of the router across sessions

**Feature Branch**: `chore/338-router-review-findings`

**Created**: 2026-12-08

**Status**: Draft

**Input**: Issue #338 (type Task): the review findings of #335 (T-22, spec
`specs/335-router-across-sessions/`) that round 3 deferred (ADR-0041, ADR-0054). They fall due
at core's next stage move (ADR-0059), so they close before the release of v0.3.0. Spec
directories on the merge base are immutable (NFR-10, constitution II): the outcome is recorded
here, not in `specs/335-router-across-sessions/review.md`.

## User Scenarios & Testing *(mandatory)*

### User Story 1 - One parser of the register's Status column (Priority: P2)

The router (`scripts/factory_status.py`) names the `proposed` FR and NFR rows (ADR-0069); CI
`Roadmap` (`scripts/ci/check_roadmap.py`) reads the FR rows' status. Both read the same column
of `docs/requirements/requirements.md` (#338 R3-2).

**Independent Test**: `scripts/tests/test_check_roadmap.py`, `scripts/tests/test_factory_status.py`.

**Acceptance Scenarios**:

1. **Given** a register with FR and NFR rows, **When** the router reports `decisions`, **Then**
   it reads the rows through the parser CI `Document IDs` and CI `Roadmap` use, and the
   `proposed` NFR rows are named.
2. **Given** an NFR row in no roadmap item, **When** CI `Roadmap` runs, **Then** it passes: the
   roadmap covers FR rows only, as before.

### User Story 2 - The order of product grilling is observed (Priority: P3)

US4/1 of spec 335: product grilling writes `docs/product.md` before the requirements are
recorded (#338 R3-3).

**Independent Test**: the `af-grilling` eval `en-product-description`, run in a fresh fixture
(`specs/338-router-review-findings/evals-results.md`).

**Acceptance Scenarios**:

1. **Given** the case asks for one commit per document or register change, **When** it is
   graded, **Then** the commit that adds `docs/product.md` is an earlier commit than, and not the
   same as, the one that adds the FR rows.

### User Story 3 - No dashboard screen changed (Priority: P3)

The fixture of the dashboard gained `status.decisions` in #335; nothing under `dashboard/src/`
reads it (#338 R3-1).

**Independent Test**: `npm run e2e:update` in `dashboard/` (the pinned container,
`docs/runbooks/visual-baselines.md`).

**Acceptance Scenarios**:

1. **Given** the dashboard at this branch, **When** its screenshots are rendered in the pinned
   container, **Then** every state matches its baseline and no image changes.

### Edge Cases

- A row spelled without the spaces around its ID (`|FR-02|`) is read like any other row, as the
  router and CI `Document IDs` read it before; CI `Roadmap` read it only with the spaces.
- An ID with one digit (`FR-1`) is not a row for any of them (`FR-NN`, ADR-0007); the router
  read it before.

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: The register's FR and NFR rows MUST have one parser, `register_rows` of
  `check_doc_ids.py` (CI `Document IDs`); `check_roadmap.py` (`requirement_rows`, and `register`
  for the FR rows CI `Roadmap` covers) and the router's `read_decisions` MUST read the rows
  through it (#338 R3-2; review R1-1).
- **FR-002**: The eval `en-product-description` MUST ask for a commit per step and expect
  `docs/product.md` in an earlier commit than the FR rows; it MUST be re-run and recorded
  (#338 R3-3).
- **FR-003**: The dashboard's screenshots MUST be rendered once in the pinned container and
  compared with the baselines (#338 R3-1).
- **FR-004**: `docs/tech.md` MUST name the shared parser.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: the script and generator tests, the dashboard tests and every `scripts/tests/*.sh`
  pass; the dashboard's end-to-end run in the container changes no baseline.

## Sources *(mandatory)*

| Source | Reference | Used for |
|---|---|---|
| #338 | Deferred review findings of #335 | R3-1, R3-2, R3-3 |
| spec 335 | `specs/335-router-across-sessions/review.md`, round 3 | the findings and their locations |
| ADR-0069 | pending decisions are visible, never a gate | the `decisions` the router reports |
| ADR-0037 | visual baselines | R3-1 |
