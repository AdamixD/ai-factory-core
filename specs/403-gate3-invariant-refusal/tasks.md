# Tasks: Gate 3 accepts an invariant's refusal

**Input**: [spec.md](spec.md), [plan.md](plan.md)

- [ ] T001 Golden slice: BR-03, `tests/vectors/large-share-note.json`, `x-invariants` on `ItemCreate`, the model validator and the registry entry; record that the golden run fails gate 3 on `develop` (red; spec FR-003, SC-001)
- [ ] T002 `stacks/fastapi/managed/api/tests/contract/conftest.py` and `test_canon.py`: leave out ST202 only for an invariant refusal (spec FR-001)
- [ ] T003 `stacks/fastapi/managed/api/tests/test_gates.py`: the accepted and rejected refusals (spec FR-002)
- [ ] T004 `stacks/fastapi/golden/golden.py`: the mutation "an invariant refused with another code" fails gate 3 (spec FR-003)
- [ ] T005 `.github/workflows/ci.yml`: the `[ui, api]` row's zod entry for `large-share-note` (spec FR-003)
- [ ] T006 `stacks/fastapi/sections/tech.md`, `skills/af-fastapi/SKILL.md` (spec FR-004)
- [ ] T007 The checks of `AGENTS.md`: both template smokes, the golden runs, the golden vectors in vitest, the unit tests (spec SC-002, SC-003)
- [ ] T008 The review round (`af-code-review`)
