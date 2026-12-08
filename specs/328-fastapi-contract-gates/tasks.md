# Tasks: `fastapi` contract gates from the first pilots (T-29)

**Input**: `specs/328-fastapi-contract-gates/` (spec.md, plan.md, research.md, quickstart.md)

**Tests**: included – every gate change has a unit test in the managed `tests/test_gates.py`, the
golden slice proves the gates end to end.

## Phase 1: Setup

- [ ] T001 Move `gates.py`, `schema_compare.py`, `tests/contract/conftest.py`, `tests/contract/test_canon.py` from `stacks/fastapi/template/` to `stacks/fastapi/managed/api/`; list them in `stacks/fastapi/stack.yaml` `managed:` with the `adopts:` hashes of research R4, and point `backend-contract` to the managed paths (plan decision 6)
- [ ] T002 Move the three gate tests from `stacks/fastapi/template/tests/test_scripts.py` to a new managed `stacks/fastapi/managed/api/tests/test_gates.py` and list it in `stack.yaml`

## Phase 2: User Story 1 – a contract-first pull request is green (P1)

- [ ] T003 [US1] Planned operations in `managed/api/scripts/gates.py`: `planned`, `drop_planned`, the value format, `x-planned` on a path item, the P5 refusal, an exposed planned operation fails (plan decision 1)
- [ ] T004 [US1] Gate 3 leaves planned operations out (`test_canon.py` `exclude`) and skips with a notice when every operation is planned (`gate_behaviour`)
- [ ] T005 [US1] Pruning of unreachable component schemas on both sides (plan decision 2)
- [ ] T006 [US1] Schema comparison: the model ahead of the first migration before P5, refused at P5 (`managed/api/scripts/schema_compare.py`, plan decision 5)
- [ ] T007 [P] [US1] Tests in `managed/api/tests/test_gates.py` for T003–T006

## Phase 3: User Story 2 – equal meaning passes gate 1 (P1)

- [ ] T008 [US2] Folding of nullable `oneOf`/`anyOf` with typed or `$ref` members in either order, the 3.1.x version, `lift_parameters` (plan decision 3)
- [ ] T009 [P] [US2] Tests for T008, and a check that gate 1's post-processing stays near ADR-0050's trigger
- [ ] T010 [US2] `skills/af-derive-model/references/contract-rules.md` and `SKILL.md`: Problem/ProblemError, named components, nullable forms, `x-planned` at P3 in an api product

## Phase 4: User Story 3 – roles in the checked contract (P1)

- [ ] T011 [US3] `managed/api/app/core/auth.py`: the `oauth2` scheme, header parsing, `Security` scopes (plan decision 4); 401/403 unchanged
- [ ] T012 [US3] Gate 1's role check and the canon's flows in `align_export`
- [ ] T013 [P] [US3] Tests: the export's security per operation, the role check's failures; `template/tests/rules/test_auth_rules.py` message
- [ ] T014 [US3] `contract-rules.md`: the `oauth2` scheme with roles as scopes (GR-AUTH-004)

## Phase 5: Golden slice and documentation

- [ ] T015 Golden canon: `openapi: 3.1.1`, `oauth2` roles, a path-level parameter, a planned `deleteItem`; `golden.py`: two mutations and the docstring table (plan decision 7)
- [ ] T016 `skills/af-fastapi/SKILL.md`: the P3 → P4 path, the gate-failure table, the single-member union pattern, the managed gate files
- [ ] T017 `skills/af-roadmap/SKILL.md`: the P3 → P4 and P4 → P5 gates of an api product; regenerate with `uv run generator/factory_sync.py`
- [ ] T018 `stacks/fastapi/sections/tech.md`, `sections/structure.md`, `docs/structure.md`, `docs/runbooks/product-sync.md`, `docs/roadmap.md` (T-29 row)

## Phase 6: User Story 4 – request types (P2, after G4)

- [ ] T019 [US4] Managed request types module and its managed test; `stack.yaml` entries; golden `ItemCreate.categoryId`; `af-fastapi` (plan decision 9, per the maintainer's G4 answer)

## Phase 7: Polish

- [ ] T020 All suites: core Python tests, generator tests, every `scripts/tests/*.sh`, `check_doc_ids`, `check_sources`, `factory_sync --check`, MUST coverage, the fastapi template smoke and `golden.py run`
- [ ] T021 `af-code-review` rounds (ADR-0071) recorded in `review.md`; PR title and body for the coordinator

## Dependencies

T001–T002 first; T003–T007 (US1), T008–T010 (US2) and T011–T014 (US3) touch `gates.py` in sequence;
T015 after T003–T012; T019 after the G4 answer; T020–T021 last.
