# Tasks: PoC-readiness fixes before the formula-maker pilot

**Input**: [spec.md](spec.md), [plan.md](plan.md)

## User Story 1 – the router never loops and agrees with CI

- [x] T001 [US1] `archive.py`: refuse a registered SHA-256, delete the original from `incoming/`, report it; `af-intake` text; tests (FR-001)
- [x] T002 [US1] `check_spec_artifacts.py`: `spec_problems(new_dirs, read)` used by `check()` (FR-002)
- [x] T003 [US1] Router: feature from committed and working-tree new spec directories, problems into gate `spec-artefacts`; `status.md`; tests (FR-002)
- [x] T004 [US1] `af-pr` step 5 takes coverage from the router (FR-003)

## User Story 2 – bootstrap of a new product

- [x] T005 [US2] `pre-push` allows creating `develop` / `main`; tests (FR-005)
- [x] T006 [US2] Runbook in the product template, template `AGENTS.md`, `factory_init.py` message (FR-004)
- [x] T007 [US2] Router step `bootstrap`; `status.md`; test (FR-004)

## User Story 3 – no branch name turns off the full path

- [x] T008 [US3] Remove the `sync/` skip from three checks; tests; `docs/tech.md` (FR-006)
- [x] T009 [US3] Branch script and command without `sync`; extension version; reinstall; test (FR-006)
- [x] T010 [US3] ADR-0019 note (FR-006)

## User Story 4 – citations

- [x] T011 [US4] Prefix core IDs in `skills/` and `agents/`, constitution principles by name (FR-007)
- [x] T012 [US4] `scripts/tests/test_core_citations.py` (FR-007)
- [x] T013 [US4] Vault ADR numbers → core numbers (FR-008)
- [x] T014 [US4] Notes in ADR-0006 and ADR-0001 (FR-009)

## User Story 5 – contract from P3

- [x] T015 [US5] `plan-react.md`, `af-prototype` build rule, constitution template VI 1.1.0; preset and bundle versions; reinstall (FR-010)

## Finish

- [x] T016 Regenerate `.claude/` (`factory_sync.py`) and run every check in `AGENTS.md`, init and template smoke where possible (SC-001, SC-002)
- [x] T018 Review round 1: ADR-0042 (proposed) instead of the ADR-0019 note, GR-GIT-004 exception, runbook with a bootstrap issue, react sections, init message and text tests (`test_poc_readiness_texts.py`), constitution header, `branch.origin`, `ROW` hash
- [x] T017 Review with `af-code-review` (record in `review.md`); then `af-pr`
