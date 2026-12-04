# Tasks: Deferred review findings come back and fall due at the stage gate

**Input**: [spec.md](spec.md), [plan.md](plan.md)

## Phase 1: Setup

- [x] T001 Confirm the baseline: `python3 -m unittest scripts.tests.test_factory_status` passes before any change (plan decision 9)

## Phase 2: Foundational

- [x] T002 `scripts/tests/test_factory_status.py`: `gh_stub(deferred=…)` with titles; tests for the count, the `next` entry (product and core), the gate (product, not core) and `null` without GitHub; run them and see them fail (spec FR-001–FR-003, SC-001; plan decision 2)

## Phase 3: User Story 1 – The router names open deferred findings (P1) 🎯 MVP

**Independent test**: the script tests of the count and the `next` entry pass; eval `en-open-deferred` passes.

- [x] T003 [US1] `scripts/factory_status.py`: `DEFERRED_PREFIX`, `title` in the issue lists, `github.open_deferred`, `deferred_step` after `bugs_step` (spec FR-001, FR-002; plan decision 1)
- [x] T004 [P] [US1] `skills/af-factory/references/status.md` and `skills/af-factory/SKILL.md` step 4: `open_deferred` and the `next` entry (spec FR-002, FR-007; plan decisions 3–4)
- [x] T005 [P] [US1] `skills/af-factory/evals/fixture.py` state `p1-deferred` and `skills/af-factory/evals/evals.json` eval `en-open-deferred` (spec FR-008; plan decision 7)

## Phase 4: User Story 2 – No stage move over open deferred findings (P1)

**Independent test**: the gate test passes; eval `pl-gate-deferred-refusal` passes.

- [x] T006 [US2] `scripts/factory_status.py` `compute_gates`: gate `deferred-findings` blocking `stage` in a product (spec FR-003; plan decision 1)
- [x] T007 [US2] `skills/af-factory/SKILL.md` step 3 and `references/status.md`: block kind `stage`, gates table row (spec FR-004; plan decisions 3–4)
- [x] T008 [US2] `skills/af-roadmap/SKILL.md` step 2: refuse the stage move; the three resolutions; issues only on a yes (spec FR-005; plan decision 5)
- [x] T009 [P] [US2] `skills/af-roadmap/evals/fixture/fixture.py` state `p1-done-deferred` and `skills/af-roadmap/evals/evals.json` eval `pl-gate-deferred-refusal` (spec FR-008; plan decision 7)

## Phase 5: User Story 3 – The issue belongs to the story's epic (P2)

**Independent test**: eval `en-defer-remarks` passes with the parent expectation.

- [x] T010 [US3] `skills/af-pr/SKILL.md` step 5: the parent epic of the story issue (spec FR-006; plan decision 6)
- [x] T011 [P] [US3] `skills/af-code-review/evals/fixture.py` state `remarks`: the story issue's parent epic; `skills/af-pr/evals/evals.json` `en-defer-remarks` expectation (spec FR-008; plan decision 7)

## Phase 6: Polish

- [x] T012 `uv run generator/factory_sync.py` (generated skills), then the checks: script and generator tests, `factory_sync --check`, `check_doc_ids`, `check_sources` (plan decision 9)
- [x] T013 Run the four evals in fresh fixture products by subagents and grade them; record the results in `specs/133-deferred-findings-due/evals-results.md` (spec FR-008, SC-002, SC-003)
- [x] T014 Review round 1 fixes: R1-7 null count after a later `gh` error (test), R1-4/R1-5 `docs/tech.md` and `docs/GLOSSARY.md`, R1-6 FR-002 wording, R1-2 a moved finding in `p1-done-deferred` and `af-roadmap` step 2, R1-3 state `remarks-no-epic` and eval `en-defer-remarks-no-epic`, R1-8/R1-9 fixture and wrap; re-run the changed and new evals

## Dependencies

- T002 before T003 and T006 (red first). T003 before T006. T004, T005, T009–T011 after the script they describe.
- US1 is the MVP; US2 builds on the count of US1; US3 is independent.

## Parallel examples

- After T006: T004, T005, T007, T008, T009, T010 and T011 touch different files.
