# Tasks: Core roadmap in the repository with core's stages

**Input**: [spec.md](spec.md), [plan.md](plan.md)

## Phase 1: Setup

- [ ] T001 Confirm the baseline: `python3 -m unittest discover -s scripts/tests -p 'test_*.py'` passes before any change

## Phase 2: Foundational

- [ ] T002 `scripts/tests/test_check_roadmap.py`: core cases (core's stages pass, product stages in core fail, `decide-at: KM3` passes in core and fails in a product, a core summary roadmap fails); run them and see them fail (spec FR-001, SC-001)
- [ ] T003 `scripts/ci/check_roadmap.py`: `STAGES["core"]`, `stage_list()`, `DECIDE_AT`, no core skip, docstring (spec FR-001; plan decision 1)

## Phase 3: User Story 2 – Core work runs through the roadmap gates (P1)

**Independent test**: the core tests of `factory_status.py` pass.

- [ ] T004 [US2] `scripts/tests/test_factory_status.py`: core reads its stage and epic, `not-in-roadmap` and `issue-parent-mismatch` in core, core's next step from a ready item, deferred findings still without a gate; see them fail (spec FR-003)
- [ ] T005 [US2] `scripts/factory_status.py`: `read_roadmap()`, the two gates, `start_work()` for core (spec FR-003; plan decision 2)

## Phase 4: User Story 1 – A contributor reads core's plan in the repository (P1) 🎯 MVP

**Independent test**: `python3 scripts/ci/check_roadmap.py` prints `[ok] Roadmap` on core.

- [ ] T006 [US1] `af-requirements`: CR-005 in `docs/requirements/changes.md`, FR-31 in `docs/requirements/requirements.md` (spec FR-007; plan decision 6)
- [ ] T007 [US1] `docs/roadmap.md` in the format with core's stages, epics E1–E6 and the migrated items (spec FR-006; plan decision 5)
- [ ] T008 [P] [US1] core CI job `Roadmap` in `.github/workflows/ci.yml` (spec FR-002; plan decision 7)

## Phase 5: User Story 3 – The maintainer refreshes core's plan with af-roadmap (P2)

**Independent test**: eval `en-core-refresh` passes.

- [ ] T009 [US3] `skills/af-roadmap/SKILL.md` (no scope, "In core") and `references/roadmap-format.md` (core stages, Next/Later items, Notes trace) (spec FR-004; plan decision 3)
- [ ] T010 [US3] `skills/af-factory/SKILL.md`, `references/paths.md`, `references/status.md` (spec FR-005; plan decision 4)
- [ ] T011 [US3] `af-roadmap` fixture state `core` and eval `en-core-refresh`; `af-factory` fixture state `core` on the shared builder and eval `en-core-develop` updated (spec FR-008; plan decision 9)

## Phase 6: Docs

- [ ] T012 [P] `AGENTS.md`, `docs/tech.md`, `docs/structure.md`, `docs/product.md`, `docs/GLOSSARY.md` (spec FR-009; plan decision 8)

## Phase 7: Polish

- [ ] T013 `uv run generator/factory_sync.py` (core gets `.claude/skills/af-roadmap`), then the checks: script and generator tests, `factory_sync --check`, `check_doc_ids`, `check_sources`, `check_roadmap`, `check_spec_artifacts`
- [ ] T014 Build both fixture states; run the two evals in fresh fixtures by subagents and grade them; record the results in `specs/184-core-roadmap/evals-results.md` (spec FR-008, SC-002)
- [ ] T015 SC-003: compare `gh issue list --state open` with the roadmap's Issue column

## Dependencies

- T002 before T003, T004 before T005 (red first). T003 before T007 (the check validates the roadmap). T006 before T007 (FR-31 cited).
- T009–T010 before T011 and T014. T013 after every source change.

## Parallel examples

- After T005: T006–T008 and T012 touch different files.
