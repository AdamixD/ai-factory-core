# Feature Specification: The canon test runs through the gates only (#396)

**Feature Branch**: `fix/396-canon-test-all-planned`

**Created**: 2026-12-09

**Status**: Draft

**Input**: Bug #396 from the pilot report-service run2 (AdamixD/ai-factory-report-service#15, T-01,
data model and contract 0.1.0). In an API-only product at P3 every canon operation carries
`x-planned`, as `af-derive-model` requires before the backend. CI `API database` then fails:
`tests/contract/test_canon.py::test_the_application_conforms_to_the_canon` leaves the planned
operations out, schemathesis gets an empty set and reports that the filter "does not match any API
operations and therefore has no effect". Defect of spec 328 (T-29): User Story 1, scenario 1, and
FR-003 (gate 3 passes with a notice when every operation is planned).

## Clarifications

### Session 2026-12-09 (triage; the variant was left to this session by the coordinating session)

- Q: Is this a defect or a requirements change? → A: Defect: spec 328 US1 scenario 1 requires the
  `db` job to pass at P3 with a fully planned canon, and FR-003 requires gate 3 to pass then.
- Q: Why does the canon test run outside the gates? → A: the template's `pyproject.toml` deselects
  contract tests (`addopts = … -m 'not contract'`, marker text "run by the gates only"), but pytest
  keeps the last `-m` it is given: the step `uv run pytest -m db` of the managed `fastapi.yml`
  replaces the `addopts` expression and collects `test_canon.py` (markers `contract` and `db`). Gate
  3 (`scripts/gates.py behaviour`) already skips a fully planned canon with a notice; the step runs
  the same test a second time, with the default number of examples, outside that rule.
- Q: Which variant: the steps exclude `contract`, or `test_canon.py` skips a fully planned canon?
  → A: the first. The workflow steps restore what `addopts` says: contract tests run in the gates
  step only. Why not the skip in `test_canon.py`:
  - it would duplicate the rule of `gate_behaviour`, and the canon test would still run twice on
    every pull request with an unplanned operation;
  - the step would keep overriding the deselection for any other contract test of the product.
- Q: The `API test` step (`-m "not db"`) has the same override; change it too? → A: Yes, to
  `-m 'not db and not contract'`: a contract test without `db` would otherwise run there outside the
  gates. The canon test carries `db`, so this step never collected it.

## User Scenarios & Testing *(mandatory)*

### User Story 1 - `API database` is green at P3 with a fully planned canon (Priority: P1)

An API-only product at P3 has a canon whose every operation carries `x-planned` and no routes yet.
`API database` runs the database tests and the contract gates, and passes; gate 3 prints its notice
that nothing is called.

**Why this priority**: the product's T-01 pull request is red on a managed file the product cannot
change, so the documented P3 → P4 path is blocked (report-service #15).

**Independent Test**: a core unit test reads the managed workflow and the template's `pytest`
configuration and evaluates each step's effective marker expression against the canon test's
markers.

**Acceptance Scenarios**:

1. **Given** the managed `fastapi.yml`, **When** any of its steps runs `pytest`, **Then** the
   effective marker expression (the step's last `-m`, else the one of `addopts`) does not select a
   test marked `contract` and `db`.
2. **Given** the step of `API database`, **When** it runs, **Then** it still selects the tests
   marked `db`.
3. **Given** a canon with an unplanned operation, **When** `API database` runs, **Then** gate 3 runs
   the canon test once, through `scripts/gates.py behaviour`.

### Edge Cases

- A product's own test marked `contract` outside `tests/contract/`: not run by either step; gate 3
  runs `tests/contract` only. The template's marker text already says contract tests are run by
  the gates only.
- Locally, `uv run pytest` applies `addopts` and never ran the canon test; unchanged.

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: Every `pytest` step of the managed `stacks/fastapi/managed/fastapi.yml` MUST exclude
  tests marked `contract`; the step of `API database` MUST still select tests marked `db`.
- **FR-002**: A core test MUST fail when a `pytest` step of that workflow would collect the canon
  test, judging the step's effective marker expression as pytest does (the last `-m` wins over
  `addopts`).
- **FR-003**: The stack's `sections/tech.md` MUST say that the canon test of gate 3 runs only in the
  gates step and is skipped while every operation is planned.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: The core test of FR-002 fails on `develop` (`852ba64`) and passes with the fix.
- **SC-002**: A product made by `factory init --stack fastapi` from this branch passes the stack
  smoke and the golden run.
- **SC-003**: Every core check of `AGENTS.md` passes with the change.

## Assumptions

- The change is not breaking (ADR-0074): no managed file goes, and the `API database` and
  `API test` steps select fewer tests (signal 5 needs a stricter check); products need no change.
- The products get the fix with their sync to the next patch release (v0.3.3).

## Sources *(mandatory)*

| Source | Reference | Used for |
|---|---|---|
| #396 | Bug, 2026-12-09 | the report, cause, scope |
| AdamixD/ai-factory-report-service#15 | report-service run2, T-01 | the failure |
| `specs/328-fastapi-contract-gates/spec.md` | US1 scenario 1, FR-003, SC-001 | the requirement the defect violates |
| FR-39 | `docs/requirements/requirements.md` | the stack `fastapi` |
| ADR-0050 | accepted | the contract gates |
| ADR-0074 | accepted | the breaking-change self-assessment |
| https://docs.pytest.org/en/stable/reference/customize.html | `addopts`, read 2026-12-09 | `addopts` comes before the command line's own options, so a step's `-m` wins (checked with pytest: `-m db` collects a test marked `contract` and `db` despite `addopts = -m 'not contract'`) |
