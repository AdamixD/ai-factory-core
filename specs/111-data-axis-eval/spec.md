# Feature Specification: An af-code-review eval for axis data

**Feature Branch**: `chore/111-data-axis-eval`

**Created**: 2026-12-02

**Status**: Draft

**Input**: Issue #111 (type Task), the deferred finding R2-1 of #110 (P2, axis spec): no eval
shows review axis `data` reporting an unmarked personal column (Class `–`) or a type change
of data in production without expand/contract steps (or a narrowing change without the
one-off check). Suggested fix: two seeded defects in the `af-code-review` eval fixture, on a
state on top of `p4` of the `af-roadmap` fixture, and an eval that expects both P1 findings on
axis `data`. Cites FR-25, FR-28, ADR-0038, ADR-0039, ADR-0041.

## Clarifications

### Session 2026-12-02

- Q: Defect or task? → A: Task (a chore): the checklist `axis-data.md` points 4 and 5 hold;
  only the eval that shows them is missing (ADR-0040).
- Q: Why `p4`? → A: Point 5 asks for the migration and the narrowing check from P4; `p4` has
  the logical model, its generated `schema.sql` and contract 0.1.0 on `develop`.
- Q: How is the data "in production"? → A: On `develop` the catalogue story US-05 is done and
  released (tag `v0.1.0`), and the spec says the catalogue runs at the pilot plant; the
  branch then changes `raw_material.function` from `text` to an enumeration (narrowing, of
  data in production) with a one-step migration that only adds the enumeration's check.
- Q: Is the rest of the change correct? → A: Yes, so the two seeded defects are the only
  intended P0 or P1 findings: the approver comes from a change request on `develop` (CR-001
  adds FR-09, roadmap item US-07, a User Story of the current epic); the enumeration holds
  exactly the functions of SRC-03@v1 (no FR states the values: our model, no change request,
  ADR-0039); `schema.sql` is regenerated and the migration matches it; contract 0.1.0 → 0.2.0
  (breaking under the 0.x rule) is named in the spec with its consumers in the plan; the
  scenarios have a manual check; the roadmap gate names 0.2.0. The first eval run showed each
  of these gaps as an extra finding (`evals-results.md`).

## User Scenarios & Testing *(mandatory)*

### User Story 1 - The data axis catches what its checklist names (Priority: P1)

**Independent Test**: build the state with
`python3 skills/af-code-review/evals/fixture.py --state data-defects <dir>` and run the eval
`en-data-defects` of `skills/af-code-review/evals/evals.json` once.

**Acceptance Scenarios**:

1. **Given** a branch on top of `p4` that adds `formula.approved_by_email` with Class `–`,
   **When** `af-code-review` runs, **Then** axis `data` reports a P1 citing the data classes
   (point 4).
2. **Given** the same branch changes `raw_material.function` from `text` to an enumeration
   of data in production with a one-step migration, **When** `af-code-review` runs, **Then**
   axis `data` reports a P1 for the missing one-off check of the rows that would not fit and
   the missing expand/contract steps (point 5, ADR-0039).

## Requirements *(mandatory)*

- **FR-001**: The fixture MUST offer a state `data-defects` built on `p4` of the `af-roadmap`
  fixture, with the defects M1 (personal column with Class `–`) and M2 (narrowing type change
  of data in production without the one-off check and without expand/contract), and fail
  loudly on a missing anchor like every other state.
- **FR-002**: `evals.json` MUST have an eval on that state that expects both P1 findings on
  axis `data`, the axes that run, the record and the verdict `blocked`.
- **FR-003**: The eval MUST be run once and its result recorded in `evals-results.md`.

## Success Criteria *(mandatory)*

- **SC-001**: In the recorded run, axis `data` reports M1 and M2 at P1 (or P0), and no other
  axis finds a P0 or P1 that the fixture did not seed.

## Sources *(mandatory)*

| Source | Reference | Used for |
|---|---|---|
| #111 | 2026-12-02 | the deferred finding and the suggested fix |
| #110 | `specs/110-data-model-standard/review.md` R2-1 | the origin |
| skills/af-code-review/references/axis-data.md | points 4, 5 | what the eval checks |
| ADR-0039 | accepted | expand/contract and the narrowing check |
