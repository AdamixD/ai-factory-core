# Tasks: A release leaves develop green

**Input**: [spec.md](spec.md), [plan.md](plan.md)

- [x] T001 `release_content` and no update in `--release` of `scripts/merge-pr.sh`; `scripts/tests/test_merge_pr_release.sh` and its CI step (spec FR-001, SC-001)
- [x] T002 default merge subject in `scripts/release.py publish`, `scripts/tests/test_release.py` (spec FR-002, SC-002)
- [x] T003 `permission-workflows: write` in `.github/workflows/product-sync.yml`, `scripts/tests/test_product_sync_workflow.py` (spec FR-003, SC-002)
- [x] T004 `docs/runbooks/release.md`, `docs/runbooks/sync-app.md`, `docs/tech.md`, the train contract, ADR-0066 (spec FR-004)
