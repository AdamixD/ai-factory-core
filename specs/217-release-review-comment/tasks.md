# Tasks: Review comment on a release pull request

**Input**: [spec.md](spec.md), [plan.md](plan.md)

- [x] T001 Regression test `test_release_pull_request_into_main`; fails on the current code (exit 2: unknown option `--target-branch`) (spec SC-001; plan decision 1)
- [x] T002 `--target-branch` and the short comment in `review_summary.py` (spec FR-001; plan decision 2)
- [x] T003 `--target-branch "$BASE_REF"` in core's and the managed `review.yml` (spec FR-002; plan decision 3)
- [x] T004 `docs/tech.md`; roadmap US-12 done (spec FR-003; plan decision 4)
