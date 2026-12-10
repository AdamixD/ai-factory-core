# Tasks: `fastapi` stack and `af-fastapi` fixes from the closing pilot

**Input**: [spec.md](spec.md), [plan.md](plan.md)

- [x] T001 [P] `stacks/fastapi/managed/api/app/core/jsontypes.py` and `tests/test_jsontypes.py`: `JsonDate` (spec FR-004)
- [x] T002 [P] `stacks/fastapi/managed/api/app/core/oidc.py` and `tests/test_oidc.py`: `Profile.name`, `Principal.name` (spec FR-002)
- [x] T003 `stacks/fastapi/template/idp/local.json`, `stacks/fastapi/managed/api/tests/test_oidc_matrix.py`, `stacks/fastapi/managed/docs/runbooks/idp-compatibility-matrix.md`: names of the local personas, the matrix confirms `name` (spec FR-003)
- [x] T004 `stacks/fastapi/managed/api/tests/test_oidc_smoke.py`: the persona and its role from the product's `idp/local.json`, the choice tested without the issuer, the roles and name of each persona; `stacks/fastapi/stack.yaml`: the smoke test under `local-ping` too (spec FR-001, FR-003)
- [x] T005 [P] `skills/af-fastapi/SKILL.md` and the docstring of `stacks/fastapi/managed/api/tests/contract/conftest.py`: the request limit and gate 3 (spec FR-005)
- [x] T006 [P] `skills/af-fastapi/SKILL.md`: `raiseload()`, bulk updates and the audit stamp, a named scalar as a `type` alias, the invariant rule as a function, `JsonDate`, `principal.name` and the product's personas (spec FR-006–FR-010)
- [x] T007 Docs: `docs/tech.md`, `stacks/fastapi/sections/tech.md` and `structure.md` (spec FR-010)
- [x] T008 The checks of `AGENTS.md`: the fastapi template smoke and the golden run, the smoke test with the product's own personas under both local profiles, the unit tests, `factory_sync.py --check` (spec SC-001–SC-004)
  - 2026-12-10 at `d93de0b`: the fastapi template smoke passed (`uv run pytest` 422 passed, the
    smoke test 6 passed under `local-entra` and 6 under `local-ping`), and so did the golden run
    (every gate, both image smokes, both eval fixtures).
  - The same product with its `idp/local.json` personas renamed (`planner`, `approver`, `reader`,
    `batch`) and their roles changed to `Plan.*`: the smoke test passed, 6 under each local profile.
  - `factory_sync.py --check`, `check_doc_ids.py`, `check_sources.py`, `check_spec_artifacts.py`,
    `check_commits.py`, `check_breaking.py` (none detected), `check_env_files.py`, MUST coverage,
    `scripts/tests` and `generator/tests`: ok.
- [ ] T009 The review round (`af-code-review`)
