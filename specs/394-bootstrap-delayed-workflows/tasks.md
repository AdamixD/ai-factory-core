# Tasks: The bootstrap runbook expects delayed workflows

**Input**: [spec.md](spec.md), [plan.md](plan.md)

- [x] T001 `scripts/tests/test_bootstrap_runbook.py`; record that it fails on `develop` (red; spec FR-003, SC-001)
- [x] T002 `stacks/common/template/docs/runbooks/bootstrap.md` steps 2 and 7 (spec FR-001, FR-002)
- [x] T003 `docs/tech.md`: the delay next to the first-push note (spec FR-003)
- [ ] T004 The checks of `AGENTS.md`, the init smoke (spec SC-002)
- [ ] T005 The review round (`af-code-review`)
- [x] T006 Review round 1: the test covers the pull request without checks and every ruled-out cause, no pilot names in the template, the name advice in step 2 of `docs/tech.md`, `step()` without a bare `assert`, "event-triggered runs" (R1-1 to R1-7)
- [x] T007 Review round 2: name the pilot that ruled out the causes (R2-1)
