# Tasks: Data model standard – conceptual and logical formats, generated DDL and the change mode

**Input**: [spec.md](spec.md), [plan.md](plan.md)

- [x] T001 [US2] `scripts/data_model_ddl.py` and `scripts/tests/test_data_model_ddl.py` (FR-003)
- [x] T002 [US1] `skills/af-grilling/references/domain-model-format.md`, `product-level.md` (FR-001)
- [x] T003 [US2] `skills/af-derive-model/references/data-model-format.md` with the rental-desk example (FR-002)
- [x] T004 [US2, US3] `af-derive-model` SKILL.md: derive and change modes, refusal before P3 (FR-006)
- [x] T005 [US3] `af-factory` `references/paths.md`: kind "model change" (FR-007)
- [x] T006 [US4] `af-code-review` `references/axis-data.md` points 4, 5 and the conceptual rules (FR-008)
- [x] T007 [US4] `af-roadmap` SKILL.md and `roadmap-format.md`: P0b and P3 evidence; `af-requirements` step 5 (FR-009)
- [x] T008 [US2] `stacks/common/stack.yaml` (managed script, class `data`), `stacks/common/managed/ci.yml` job `Data model` (FR-004)
- [x] T009 [US2] Core `ci.yml`: job `Data model` on PostgreSQL 16; Init smoke (FR-005)
- [x] T010 Fixtures: conceptual domain models, state `p4`, `formula_data_model()`, `schema.sql` in the `af-code-review` fixture; `af-factory` state `p4` (FR-010)
- [x] T011 Evals: `en-derive-ui`, new `en-change-p4`, `pl-change-before-p3`, `en-model-change`, `en-gate-p4-refusal`; `af-requirements` expectation (FR-010)
- [x] T012 [US4] CR-003 and FR-28 replacing FR-16 via `af-requirements` (FR-011)
- [x] T013 `docs/tech.md`, `docs/structure.md`, template `AGENTS.md` (data model rule, `Data model` check), `docs/structure.md` and `docs/tech.md` (with the missing CI names `Roadmap`, `Contract`), GLOSSARY (FR-012, FR-004)
- [x] T014 `uv run generator/factory_sync.py`
- [x] T015 Run the new and changed evals; results in `evals-results.md` (SC-001)
- [ ] T016 Every check in `AGENTS.md` (SC-002); review with `af-code-review`; `af-pr`
