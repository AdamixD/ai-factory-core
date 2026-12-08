# Tasks: Issue types instead of labels, and plain bot comments

**Input**: [spec.md](spec.md), [plan.md](plan.md)

- [x] T001 Migrate core's issues (types, labels, titles) and record every change in `migration.md` (spec FR-001; plan 1)
- [x] T002 [P] "Filing an issue" in `docs/runbooks/issue-types.md`; pointers in `af-ui`, `af-triage`, `af-roadmap`, `docs/runbooks/product-sync.md`; `factory sync` (spec FR-002; plan 2)
- [x] T003 [P] GR-GIT-007 in `policies/git/POLICY.md`, version bump, `factory sync` (spec FR-003; plan 3)
- [x] T004 CI `Issue type`: untyped issue fails where types are offered; tests in `scripts/tests/test_check_issue_type.py`; `docs/tech.md`, runbook "Without the types" (spec FR-003, US3; plan 4)
- [x] T005 Review comment heading, no footer, no IDs; tests in `scripts/tests/test_review_summary.py` and the dashboard fixture; workflow step names, CI init-smoke grep, `docs/tech.md` (spec FR-004, FR-006, US4; plan 5)
- [x] T006 [P] Sync and skill-drift texts without process IDs; tests in `generator/tests/test_product_sync.py` (spec FR-005, US5; plan 6)
- [x] T007 [P] ADR-0072 and its index row; CR-012 and FR-46 through `af-requirements`; roadmap row T-38 (plan 7)
- [ ] T008 Checks of `AGENTS.md` (doc IDs, sync, must coverage, unit tests, spec artefacts, commits, init smoke) and `af-code-review`
