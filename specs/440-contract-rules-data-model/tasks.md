# Tasks: Contract rules and data model fixes from the closing pilot

**Input**: Design documents from `specs/440-contract-rules-data-model/` (spec.md, plan.md)
**Tests**: `scripts/tests/test_data_model.py`, `stacks/fastapi/managed/api/tests/test_gates.py`,
the template smoke and the golden run of the `fastapi` stack.

## Format: `[ID] [P?] [Story] Description`

## Phase 1: User Story 3 – A column can hold several data classes (P1)

- [ ] T001 [US3] Tests of class lists and their ERRORs in `scripts/tests/test_data_model.py`
- [ ] T002 [US3] Parse and lint the Class cell as a list in `scripts/data_model.py`; `model.json` array; DDL comment in `scripts/data_model_ddl.py`
- [ ] T003 [US3] `data_class` as an array in `stacks/common/managed/data-model.schema.json`; regenerate every `model.json` in core
- [ ] T004 [P] [US3] GR-DATA-015 in `policies/data-model/POLICY.md`; Class row and comment in `skills/af-derive-model/references/data-model-format.md`; `axis-data.md` item 4

## Phase 2: User Story 2 – A comment change of the model reaches the database (P1)

- [ ] T005 [US2] Tests of the comment comparison in `stacks/fastapi/managed/api/tests/test_gates.py`
- [ ] T006 [US2] Compare comments and print the statements in `stacks/fastapi/managed/api/scripts/schema_compare.py`; docstring of `stacks/fastapi/template/scripts/db_checks.py`
- [ ] T007 [P] [US2] `stacks/fastapi/sections/tech.md`, `skills/af-fastapi/SKILL.md`, `af-derive-model` Change step 6

## Phase 3: User Stories 1, 4, 5 – contract rules (P1, P2)

- [ ] T008 [US1] "Errors" row (422, pointer) and Derive step 6
- [ ] T009 [US4] "Invariants" row and Derive step 7
- [ ] T010 [US5] "Version" row, Change step 4 and `axis-contract.md` items 1 and 2

## Phase 4: Polish

- [ ] T011 ADR-0093 and its index row in `docs/adr/README.md`; `docs/` mentions of the comparison and the class
- [ ] T012 Regenerate with `uv run generator/factory_sync.py`; run the local checks, the template smoke and the golden run; record results in plan.md "Validation"
- [ ] T013 Roadmap row T-57 `done` in `docs/roadmap.md`

## Dependencies

T002 after T001; T003 after T002; T006 after T005; T012 after T001–T011.
