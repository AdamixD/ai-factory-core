# Tasks: A release leaves develop green

**Input**: [spec.md](spec.md), [plan.md](plan.md)

- [x] T001 no update in `--release` of `scripts/merge-pr.sh`; `scripts/ci/check_base_is_current.py` shared by the train and CI `Base is current` of core and of products (`stacks/common/managed/ci.yml`, `stacks/common/stack.yaml`); `scripts/tests/test_merge_pr_release.sh` and its CI step, `scripts/tests/test_check_base_is_current.py` (spec FR-001, FR-005, SC-001, SC-002)
- [x] T002 default merge subject in `scripts/release.py publish`, `scripts/tests/test_release.py` (spec FR-002, SC-002)
- [x] T003 `permission-workflows: write` in `.github/workflows/product-sync.yml`, `scripts/tests/test_product_sync_workflow.py` (spec FR-003, SC-002)
- [x] T004 `docs/runbooks/release.md`, `docs/runbooks/sync-app.md`, `docs/tech.md`, `policies/git/POLICY.md` GR-GIT-005, ADR-0066; `docs/requirements/requirements.md` NFR-03 and `docs/requirements/changes.md` CR-008; spec 001's contract row for `--release` stays accurate and is not changed (spec FR-004)
