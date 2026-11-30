# Tasks: Base preset with the product constitution, a Sources section in specs, and the react bundle

**Input**: `specs/045-base-preset-react-bundle/spec.md`, `plan.md`, `research.md`.

## Phase 1: Setup

- [x] T001 Create issue #45 and branch `feat/45-base-preset-react-bundle` (core extension script)
- [x] T002 Record the maintainer's decisions (spec, Clarifications) and the Spec Kit facts (research.md)

## Phase 2: Presets and bundles (US1, US2, US3)

- [ ] T003 [P] [US1] [US2] `speckit/presets/ai-factory-base/` – `preset.yml`, `README.md`, `templates/constitution-template.md` (plan §2), `templates/spec-sources.md` (plan §3) (FR-001, FR-002, FR-003)
- [ ] T004 [P] [US3] `speckit/presets/ai-factory-react/` – `preset.yml`, `README.md`, `templates/plan-react.md`, `templates/tasks-react.md` (plan §4) (FR-004)
- [ ] T005 [US3] `speckit/bundles/ai-factory/` and `speckit/bundles/ai-factory-react/` – `bundle.yml`, `README.md`; `specify bundle validate --offline` on both (plan §5) (FR-005)

## Phase 3: Sources check (US2)

- [ ] T006 [US2] `scripts/ci/check_spec_artifacts.py`: `sources_problem()` over new spec directories (plan §3) (FR-010, FR-011)
- [ ] T007 [US2] `scripts/tests/test_check_spec_artifacts.sh`: fixtures write a spec with Sources; new cases – filled row, `None – reason`, missing section, placeholder row, comment only, empty reason, old spec directory untouched (FR-010, FR-011)

## Phase 4: init (US1, US3)

- [ ] T008 [US1] [US3] `generator/factory/init.py`: `speckit_layers()`, preset and bundle installs in `install_speckit()`, constitution and product lock in `plan()` (plan §6) (FR-006, FR-007)
- [ ] T009 [US1] [US3] `generator/tests/test_init.py`: fake runner – command order for no stack and `react`; constitution rendered without placeholders; product lock with the stack entries; `--skip-speckit` writes neither; missing base preset refused; bundle component versions equal the component sources (FR-006, FR-007)

## Phase 5: Core install and drift (US4)

- [ ] T010 [US4] `.factory/speckit.lock.json` `presets` and `bundles`; install `ai-factory-base` and bundle `ai-factory` in core at the pin; confirm research R4 (other `.specify/` files touched) and the reinstall commands (FR-008)
- [ ] T011 [US4] `scripts/ci/check_speckit_drift.py`: presets in step 3, offline step `bundles`, presets and bundles in the fresh install (plan §7) (FR-009)
- [ ] T012 [US4] `scripts/tests/test_check_speckit_drift.py` (new): preset copy equal / differing / missing file, bundle record missing / wrong version / wrong components (FR-009)

## Phase 6: CI and documents

- [ ] T013 `.github/workflows/ci.yml` `Init smoke`: constitution, Sources in the resolved spec template, bundle record; second product `--ui web --stack react` with the react sections and both bundles (FR-013)
- [ ] T014 [P] `docs/tech.md`, `docs/structure.md`, `docs/GLOSSARY.md`, `stacks/common/template/AGENTS.md` (plan §8) (FR-012)
- [ ] T015 [P] `docs/adr/ADR-0027-…md` (proposed, refines ADR-0005) + index row; FR-17 in `docs/requirements/requirements.md` (FR-012)

## Phase 7: Verification

- [ ] T016 Run every check in `AGENTS.md` (including the drift check online and the `Init smoke` steps locally for both products, and the template smoke because `stacks/common/` changes) and record the result in the pull request description
- [ ] T017 Review the presets against `writing-for-agents` rules (short, testable instructions; placeholders explained) and the constitution against ADR-0022..0026

## Dependencies

T003–T005 before T008–T010; T006 before T007; T008 before T009; T010 before T011–T012; T013 after T008 and T010; T016 last.
