# Tasks: Product sync, merge train and bootstrap fixes from the first pilots

**Input**: [spec.md](spec.md), [plan.md](plan.md)

- [x] T001 Required product changes in sync: `Report.required`, `required_changes()`, the report line and the pull request section; tests in `generator/tests/test_product_sync.py` (spec FR-001, FR-002, US1)
- [x] T002 The Actions policy note of the merge train (`event_policy_note`); cases in `scripts/tests/test_merge_pr_core_sync.sh` (spec FR-003, FR-004, US2)
- [x] T003 The base's `workflow_dispatch` exception in `CHECK_RUNS_JQ`, `checks_state` and `wait_for_checks`; cases in `scripts/tests/test_checks_state.sh` (spec FR-005, US3.1)
- [x] T004 ADR-0070 and its index row; the first-sync note of the sync pull request body and its test; `docs/runbooks/product-sync.md` section 4 (spec FR-006, FR-009, US3.3)
- [x] T005 `docs/runbooks/sync-app.md` section 4 and `docs/runbooks/merge-train.md` (spec FR-007, US3.2)
- [x] T006 Bootstrap runbook template: step 2 URL by protocol, the Actions policy before the push, step 7 dispatch (spec FR-008, US3.4)
- [x] T007 `docs/tech.md` and the roadmap rows T-28 and T-32
- [x] T008 The checks of `AGENTS.md` (sync, IDs, unit tests, init and template smoke) and the review round
