# Tasks: Invariant vectors and gate 3 fixes from the closing pilot

**Input**: [spec.md](spec.md), [plan.md](plan.md)

- [x] T001 `stacks/fastapi/managed/api/tests/contract/conftest.py`: `operation_invariants`, `conflict_failure` and `contract_schema` with `\x00` turned off (spec FR-001, FR-003)
- [x] T002 `stacks/fastapi/managed/api/tests/contract/test_canon.py`: load the canon through `contract_schema`; fail a positive case's unbound 409 (spec FR-001)
- [x] T003 `stacks/fastapi/managed/api/tests/test_gates.py`: the accepted and failing 409s, the unchanged statuses and operations, `allow_x00` off in every phase (spec FR-002, FR-003)
- [x] T004 [P] `stacks/react/template/src/test/vectors.ts`, `vectors.test.ts`, `src/domain/invariants.test.ts`: planned invariants from the canon, a vector waits for its planned operations (spec FR-004)
- [x] T005 [P] `stacks/common/template/tests/vectors/README.md` and the comment example of `stacks/react/template/src/domain/invariants.ts`: the neutral example, P1 with a prototype, both refusals at P3 (spec FR-005)
- [x] T006 [P] `skills/af-fastapi/evals/fixture/discount/` and `skills/af-fastapi/evals/evals.json`: the discount rule as BR-04, the golden BR-02 kept (spec FR-006)
- [x] T007 Docs: `stacks/fastapi/sections/tech.md`, `skills/af-fastapi/SKILL.md`, `stacks/react/sections/tech.md` and `structure.md`, `docs/tech.md` (spec FR-007)
- [x] T008 The checks of `AGENTS.md`: the fastapi and react template smokes, the golden run, the unit tests, `factory_sync.py --check` (spec SC-003, SC-004)
- [x] T010 `.github/workflows/ci.yml`: the `[ui, api]` row runs the golden vectors a second time without the `note` entry and finds `note.json` waiting (spec FR-004)
- [x] T011 Before the review: a test that only a positive case's 409 is bound (`unbound_conflict` in `conftest.py`), gate 3's NUL rule in `skills/af-fastapi/SKILL.md`, `docs/tech.md` leaves the operation-level placement in the contract rules to #440, `set -o pipefail` in the CI step (spec AC US1/4, FR-007)
- [ ] T009 The review round (`af-code-review`)
