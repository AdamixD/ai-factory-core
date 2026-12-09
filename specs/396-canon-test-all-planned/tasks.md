# Tasks: The canon test runs through the gates only

**Input**: [spec.md](spec.md), [plan.md](plan.md)

- [x] T001 `generator/tests/test_fastapi_workflow.py`: every `pytest` step of the managed workflow leaves the canon test out; record that it fails on `develop` (red; spec FR-002, SC-001)
- [x] T002 `stacks/fastapi/managed/fastapi.yml`: both `pytest` steps exclude `contract` (spec FR-001)
- [x] T003 `stacks/fastapi/sections/tech.md`: the CI row (spec FR-003)
- [x] T004 The checks of `AGENTS.md`: the stack smoke and the golden run of `fastapi`, the unit tests (spec SC-002, SC-003)
- [ ] T005 The review round (`af-code-review`)
- [x] T006 Review round 1: a contract test without `db` is checked in every step, the expression is checked before `eval`, continued lines are joined (R1-1 to R1-3)
