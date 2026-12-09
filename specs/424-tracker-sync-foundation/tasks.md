# Tasks: `tracker-sync` foundation

**Input**: [spec.md](spec.md), [plan.md](plan.md)

Tests are requested (spec SC-001 to SC-006, plan "Tests"): each story's tests come first and fail
before its implementation.

## Phase 1: Setup

- [ ] T001 `scripts/jira_openapi_pin.py` and `scripts/tests/fixtures/jira/swagger-v3.extract.json`: the refresh script and the extract of the plan's `OPERATIONS` from the upstream file of 2026-12-09 (sha256 `eee1376c…`), with `x-pin` (spec FR-013)
- [ ] T002 [P] `scripts/tests/openapi_check.py`: the minimal validator and the operation matcher of the plan (spec FR-012, FR-013)

## Phase 2: Foundational

- [ ] T003 `scripts/tests/fake_jira.py`: the fake with the trial project's shape, authentication, scope check, routing against the pin, request and response validation into `violations`, `requests`, `writes()` and `fail_next` (spec FR-012)
- [ ] T004 `scripts/tests/test_tracker_sync_contract.py`: the pin's integrity, every pinned operation against the fake without violation, the fake's refusals, validator cases; red before T005 (spec FR-013, SC-004)
- [ ] T005 `scripts/tracker_sync.py`: constants, `OPERATIONS`, the mirrored profile rules, `read_target`, `ConfigError`, `TrackerError`, the `Jira` client (cloudId, authentication, dry-run, retries), `main` with the overlay-off path and `--print-tracker` (spec FR-001 to FR-006, FR-011)

## Phase 3: User Story 1 – `bootstrap` checks the Jira project (P1)

Independent test: `bootstrap` against the fake trial project reports no gap; removing one element yields exactly that gap.

- [ ] T006 [US1] `scripts/tests/test_tracker_sync.py`: profile reading, overlay off in every mode, the `project` and `full` stubs (no request; no token → 2), the trial shape without gaps, one test per gap, the warnings, the stopping gaps, the scope probes, Basic, retries, tenant info failure, paging, the token never printed; red before T007 (spec FR-002 to FR-005, FR-007 to FR-011, SC-001, SC-003)
- [ ] T007 [US1] `scripts/tracker_sync.py`: `bootstrap` (steps 1–9 of the plan), `Report` and its text, Markdown and JSON renderers, exit statuses (spec FR-007 to FR-010)
- [ ] T008 [US1] `generator/tests/test_tracker_sync_profile.py`: the mirrored rules equal `generator/factory/profile.py` and both readers agree (spec FR-002)

## Phase 4: User Story 2 – dry-run (P1)

Independent test: a dry-run `bootstrap` sends no write and marks the write scope "not checked".

- [ ] T009 [US2] `scripts/tests/test_tracker_sync.py`: dry-run cases (zero writes counted by the fake, planned writes listed, "not checked"); red before T010 if T007 did not already cover it (spec FR-006, SC-002)
- [ ] T010 [US2] `scripts/tracker_sync.py`: the dry-run in the client and the report (spec FR-006)

## Phase 5: User Story 3 – one managed workflow (P1)

Independent test: the workflow's structure, the managed entries, and a product made by init has both files and runs with the overlay off.

- [ ] T011 [US3] `scripts/tests/test_tracker_sync_workflow.py`: triggers, cron, inputs, permissions, concurrency, the profile and Jira jobs, the mode mapping, the `managed:` entries, and no Jira in CI or the merge train; red before T012 (spec FR-014 to FR-016, SC-005)
- [ ] T012 [US3] `stacks/common/managed/tracker-sync.yml` and the two `managed:` entries in `stacks/common/stack.yaml` (spec FR-014, FR-015)
- [ ] T013 [US3] `.github/workflows/ci.yml` init smoke: both files in the product and `--mode full` with the overlay off exits 0 (spec SC-006)

## Phase 6: User Story 4 – the real API (P2)

- [ ] T014 [US4] Run the whole suite and confirm `fake.violations` is empty everywhere and every operation the bot calls is pinned; close any gap T004 left (spec FR-012, FR-013, SC-004)

## Phase 7: User Story 5 – runbook and docs (P2)

- [ ] T015 [US5] `docs/runbooks/jira-overlay.md` (spec FR-017)
- [ ] T016 [P] `docs/tech.md`, `docs/architecture.md`, `docs/structure.md` (spec FR-018)

## Phase 8: Polish

- [ ] T017 Checks of AGENTS.md: script and generator unit tests, `factory_sync.py --check`, `check_must_coverage.py --list`, `check_sources.py`, `check_doc_ids.py`, `check_env_files.py`, `check_spec_artifacts.py`, the init and React template smoke
- [ ] T018 `af-code-review` round(s), recorded in `review.md`
- [ ] T019 `docs/roadmap.md`: US-35 `done` with `#424`, in its own commit (af-pr step 4)

## Dependencies

T001, T002 → T003 → T004 → T005 → T006 → T007 → T009 → T010; T005 → T011 → T012 → T013; T007 → T008; T010, T013 → T014 → T015, T016 → T017 → T018 → T019.
