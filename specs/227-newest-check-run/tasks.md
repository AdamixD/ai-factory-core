# Tasks: The merge train counts only the newest run of each check

**Input**: [spec.md](spec.md), [plan.md](plan.md)

- [x] T001 newest run per app, workflow file, event and name in `CHECK_RUNS_JQ`; read the workflow runs in `checks_state`; require `jq` (spec FR-001, FR-002; plan design)
- [x] T002 fixture cases in `scripts/tests/test_checks_state.sh`; JSON fakes in `test_merge_pr_body.sh`, `test_merge_pr_core_sync.sh`, `test_merge_pr_hotfix.sh` (spec SC-001, SC-002, FR-003)
- [x] T003 `docs/tech.md` merge train row, `docs/runbooks/merge-train.md`, the dry run note in `docs/runbooks/product-sync.md` (spec FR-004)
