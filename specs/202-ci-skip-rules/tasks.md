# Tasks: CI that skips only what a change cannot affect

**Input**: [spec.md](spec.md), [plan.md](plan.md)

- [x] T001 `scripts/ci/ci_scope.py` with the lists and rules 1–4, 6 (spec FR-001; plan decision 1)
- [x] T002 Core `ci.yml`: schedule, concurrency, `CI scope`, the two smokes (spec FR-002, FR-003; plan decision 2)
- [x] T003 Managed `react` workflow and the managed script (spec FR-004; plan decision 3)
- [x] T004 `review.yml` rule 6 (spec FR-005; plan decision 4)
- [x] T005 `scripts/tests/test_ci_scope.py` (spec FR-006, SC-001; plan decision 5)
- [x] T006 `docs/tech.md`, `docs/structure.md`, roadmap (spec FR-007; plan decision 6)
- [ ] T007 After the merge: a documentation-only pull request shows the skip (spec SC-002)
