# Feature Specification: Cite FR-25 instead of the deprecated FR-19 outside docs/

**Feature Branch**: `chore/102-cite-fr-25`

**Created**: 2026-12-02

**Status**: Draft

**Input**: Issue #102 (type Task): FR-19 is `deprecated (→ FR-25)` since #101 (CR-001
accepted), but files outside `docs/` still cite FR-19 as the current requirement: `AGENTS.md`,
the skills `af-code-review` and `af-pr` (and their generated copies), the `af-factory` eval,
the workflows `ci.yml`, `review.yml` and the managed `review.yml` that reaches products, and
the review and merge scripts with their tests. Cites CR-001, FR-25, ADR-0041.

## Clarifications

### Session 2026-12-02

- Q: Defect or task? → A: Task (a chore): FR-25 holds and is met; only the citations are
  stale (ADR-0040).
- Q: What about `docs/` and `specs/`? → A: They stay: the register, CR-001, the ADRs and the
  specs record history and cite FR-19 as it was when they were written.
- Q: How does it stay fixed? → A: A standard-library test reads the deprecated rows of the
  register and fails on any of their IDs cited in a tracked file outside `docs/` and
  `specs/`, naming `path:line` and the replacement. In files that reach products or hold
  product fixtures a bare ID is a product's record, so there only `core <ID>` counts, and a
  bare ID only where core speaks for itself: the module docstring and `#` comments of
  `scripts/`, `generator/` and `stacks/<stack>/managed/`. The eval texts of `skills/*/evals/`
  cite a fixture's product IDs bare, so a core ID there is `core <ID>`.
- Q: Who learns the rule? → A: The register's deprecation rule names it, so the author of a
  change request moves the citations in the same pull request.

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Agents and CI cite the current review requirement (Priority: P1)

**Independent Test**: `python3 -m unittest scripts.tests.test_deprecated_citations`.

**Acceptance Scenarios**:

1. **Given** the files outside `docs/` and `specs/`, **When** they cite the review
   requirement, **Then** they cite FR-25 (`core FR-25` in skills, the eval and the managed
   workflow, which reach products).
2. **Given** a tracked file outside `docs/` and `specs/` that cites a requirement whose
   register row is `deprecated (→ X)` (as `core <ID>`, or bare in a core-only file),
   **When** the test runs, **Then** it fails and names the file, the line, the ID and X.

## Requirements *(mandatory)*

- **FR-001**: Files outside `docs/` and `specs/` MUST NOT cite a deprecated FR or NFR.
- **FR-002**: Generated copies (`.claude/skills/`) MUST come from `factory sync`, not hand edits.
- **FR-003**: The register's deprecation rule MUST name the move of citations and the test.

## Success Criteria *(mandatory)*

- **SC-001**: The new test fails on `develop` before the fix, naming every location of #102
  but the eval text `skills/af-factory/evals/evals.json:40` (a bare ID in an eval is a
  product's; the fix writes `core FR-25` there, which the test checks), and passes after it.

## Sources *(mandatory)*

| Source | Reference | Used for |
|---|---|---|
| #102 | 2026-12-02 | the list of locations |
| CR-001 | accepted | FR-19 → FR-25 |
| docs/requirements/requirements.md | FR-19, FR-25 rows | the deprecation |
