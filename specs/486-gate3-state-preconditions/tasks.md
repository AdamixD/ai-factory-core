# Tasks: Gate 3 accepts a declared state-precondition 409

**Input**: [spec.md](spec.md), [plan.md](plan.md)

- [x] T001 `stacks/fastapi/managed/api/tests/contract/conftest.py`: `operation_preconditions`, `conflict_failure` accepts listed preconditions and binds an operation with only `x-preconditions`, docstring (spec FR-001)
- [x] T002 `stacks/fastapi/managed/api/tests/contract/test_canon.py`: docstring (spec FR-001)
- [x] T003 `stacks/fastapi/managed/api/tests/test_gates.py`: the accepted and failing 409s with preconditions, the list's reading, positive cases only (spec FR-002)
- [x] T004 [P] `skills/af-derive-model/references/contract-rules.md`, `skills/af-derive-model/SKILL.md`, `skills/af-code-review/references/axis-contract.md`: `x-preconditions` and its version reading (spec FR-003)
- [x] T005 [P] `skills/af-fastapi/SKILL.md`, `stacks/fastapi/sections/tech.md`, `docs/tech.md`: gate 3 with `x-preconditions` (spec FR-003)
- [x] T006 `uv run generator/factory_sync.py`; the checks of `AGENTS.md`: the fastapi template smoke, the golden run, the unit tests, `factory_sync.py --check` (spec SC-002, SC-003)
- [ ] T007 The review round (`af-code-review`)
