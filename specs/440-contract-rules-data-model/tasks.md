# Tasks: Contract rules and data model fixes from the closing pilot

**Input**: Design documents from `specs/440-contract-rules-data-model/` (spec.md, plan.md)
**Tests**: `scripts/tests/test_data_model.py`, `stacks/fastapi/managed/api/tests/test_gates.py`,
the template smoke and the golden run of the `fastapi` stack.

## Format: `[ID] [P?] [Story] Description`

## Phase 1: User Story 3 – A column can hold several data classes (P1)

- [X] T001 [US3] Tests of class lists and their ERRORs in `scripts/tests/test_data_model.py`
- [X] T002 [US3] Parse and lint the Class cell as a list in `scripts/data_model.py`; `model.json` array; DDL comment in `scripts/data_model_ddl.py`
- [X] T003 [US3] `data_class` as an array and `format` 2 in `stacks/common/managed/data-model.schema.json`, `scripts/data_model.py` and `scripts/data_model_diagram.py`; regenerate every `model.json` in core
- [X] T004 [P] [US3] GR-DATA-015 in `policies/data-model/POLICY.md`; Class row and comment in `skills/af-derive-model/references/data-model-format.md`; `axis-data.md` item 4

## Phase 2: User Story 2 – A comment change of the model reaches the database (P1)

- [X] T005 [US2] Tests of the comment comparison in `stacks/fastapi/managed/api/tests/test_gates.py`
- [X] T006 [US2] Compare comments and print the statements in `stacks/fastapi/managed/api/scripts/schema_compare.py`; docstring of `stacks/fastapi/template/scripts/db_checks.py`
- [X] T007 [P] [US2] `stacks/fastapi/sections/tech.md`, `skills/af-fastapi/SKILL.md`, `af-derive-model` Change step 6

## Phase 3: User Stories 1, 4, 5 – contract rules (P1, P2)

- [X] T008 [US1] "Errors" row (422, pointer) and Derive step 6
- [X] T009 [US4] "Invariants" row and Derive step 7
- [X] T010 [US5] "Version" row, Change step 4 and `axis-contract.md` items 1 and 2

## Phase 4: Polish

- [X] T011 ADR-0093 and its index row in `docs/adr/README.md`; `docs/` mentions of the comparison and the class
- [X] T012 Regenerate with `uv run generator/factory_sync.py`; run the local checks, the template smoke and the golden run; record results in plan.md "Validation"
- [X] T013 Roadmap row T-57 `done` in `docs/roadmap.md`
- [X] T014 [US2] Golden mutation "a column comment of `schema.sql` that no migration sets" in `stacks/fastapi/golden/golden.py`
- [X] T015 [P] [US1] [US2] [US3] `af-derive-model` evals: the 422 in `en-derive-ui` and `en-service-from-postman`, new `en-change-class-p4`

## Dependencies

T002 after T001; T003 after T002; T006 after T005; T012 after T001–T011.
