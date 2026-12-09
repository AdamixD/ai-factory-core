# Tasks: Gate 3 accepts an invariant's refusal

**Input**: [spec.md](spec.md), [plan.md](plan.md)

- [x] T001 Golden slice: BR-03, `tests/vectors/large-share-note.json`, `x-invariants` on `ItemCreate`, the model validator and the registry entry; red: with `develop`'s `test_canon.py` and `conftest.py`, `gates behaviour` fails ST202 on `POST /v1/items` with `large-share-without-note` (spec FR-003, SC-001)
- [x] T002 `stacks/fastapi/managed/api/tests/contract/conftest.py` and `test_canon.py`: leave out ST202 only for an invariant refusal (spec FR-001)
- [x] T003 `stacks/fastapi/managed/api/tests/test_gates.py`: the accepted and rejected refusals (spec FR-002)
- [x] T004 `stacks/fastapi/golden/golden.py`: the mutations "an invariant refused with a code its vector does not name" and "a 422 for an invariant the canon does not name" fail gate 3 (spec FR-003)
- [x] T005 `.github/workflows/ci.yml`: the `[ui, api]` row's zod entry for `large-share-note` (spec FR-003)
- [x] T006 `stacks/fastapi/sections/tech.md`, `skills/af-fastapi/SKILL.md` (spec FR-004)
- [x] T007 The checks of `AGENTS.md`: both template smokes, the golden runs, the golden vectors in vitest, the unit tests (spec SC-002, SC-003)
- [ ] T008 The review round (`af-code-review`)
- [x] T009 Review round 1: the registry wraps `ItemCreate` and the rule lives in `schemas.py`; a mutation shows every other check still runs on an accepted refusal; the golden vectors in `docs/tech.md`; the eval fixtures in the plan and in step (the `gate-failure` fixture's validator); `UNPROCESSABLE` in `test_canon.py`
