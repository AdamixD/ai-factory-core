# Tasks: `fastapi` stack and `af-fastapi` fixes from the closing pilot

**Input**: [spec.md](spec.md), [plan.md](plan.md)

- [ ] T001 [P] `stacks/fastapi/managed/api/app/core/jsontypes.py` and `tests/test_jsontypes.py`: `JsonDate` (spec FR-004)
- [ ] T002 [P] `stacks/fastapi/managed/api/app/core/oidc.py` and `tests/test_oidc.py`: `Profile.name`, `Principal.name` (spec FR-002)
- [ ] T003 `stacks/fastapi/template/idp/local.json`, `stacks/fastapi/managed/api/tests/test_oidc_matrix.py`, `stacks/fastapi/managed/docs/runbooks/idp-compatibility-matrix.md`: names of the local personas, the matrix confirms `name` (spec FR-003)
- [ ] T004 `stacks/fastapi/managed/api/tests/test_oidc_smoke.py`: the persona and its role from the product's `idp/local.json`, the choice tested without the issuer (spec FR-001)
- [ ] T005 [P] `skills/af-fastapi/SKILL.md` and the docstring of `stacks/fastapi/managed/api/tests/contract/conftest.py`: the request limit and gate 3 (spec FR-005)
- [ ] T006 [P] `skills/af-fastapi/SKILL.md`: `raiseload()`, bulk updates and the audit stamp, a named scalar as a `type` alias, the invariant rule as a function, `JsonDate`, `principal.name` and the product's personas (spec FR-006–FR-010)
- [ ] T007 Docs: `docs/tech.md`, `stacks/fastapi/sections/tech.md` and `structure.md` (spec FR-010)
- [ ] T008 The checks of `AGENTS.md`: the fastapi template smoke and the golden run, the smoke test with the product's own personas under both local profiles, the unit tests, `factory_sync.py --check` (spec SC-001–SC-004)
- [ ] T009 The review round (`af-code-review`)
