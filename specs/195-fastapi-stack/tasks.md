# Tasks: Stack package `fastapi`

**Input**: [spec.md](spec.md), [plan.md](plan.md)

## Phase 1 – package, quality gates, data layer

- [x] T001 Roadmap: US-04 in progress, then done with this pull request (plan decision 20)
- [x] T002 Generator: `backend-contract:` in `stack.yaml` (validated for packages providing `api`), managed files inside the package directory; `test_backend_contract.py` against the table in `stacks/README.md` (spec US6, FR-020; plan decisions 2, 15)
- [x] T003 `stacks/fastapi/stack.yaml`, `template/` skeleton: `pyproject.toml`, `uv.lock`, `.python-version`, `app/main.py`, `/health`, `/v1` (spec US1, FR-001, FR-002; plan decisions 1, 2)
- [x] T004 `app/core/`: settings, JSON logs with `trace_id` and redaction, problems, telemetry, db, auth extension point, source adapters; tests (spec US1, FR-002, FR-011; plan decision 3)
- [x] T005 ruff, mypy, ty, import-linter, licence check; rule tests and fixtures for GR-ERR-001..004, GR-LOG-001..003, GR-SEC-001..002 (spec US1, FR-003–FR-007; plan decisions 4–6)
- [x] T006 Data layer: managed `compose.yaml`, test database fixture, no-SQLite test, Alembic, `baseline_migration.py`, `schema_compare.py`, narrowing check (spec US2, FR-009–FR-011; plan decision 7)
- [x] T007 Managed `fastapi.yml` and the package's smoke (spec FR-008; plan decision 14)
- [x] T008 Core `Template smoke (fastapi)` for `[fastapi]` and `[react, fastapi]`, Init smoke of the preset and bundle; PostgreSQL digest and log schema tests; the golden slice moves to T012 (data and contract parts share its models) (spec FR-020; plan decisions 14, 16)
- [x] T009 `sections/`, Spec Kit preset and bundle `ai-factory-fastapi` (spec US5, FR-019; plan decision 18)

## Phase 2 – contract gates

- [x] T010 `gates.py`: gate 1 with post-processing and allowlist, gate 2, gate 3 (Schemathesis from the canon), skip rule and stage P4 rule (spec US3, FR-012, FR-014; plan decisions 9, 10)
- [x] T011 `check_contract.py` rules 5 (canon check) and 6 (GR-API-001); `policies/api/POLICY.md`; decimal type pattern; `af-derive-model` line (spec US3, FR-013, FR-015; plan decisions 11, 13)
- [x] T012 Golden slice (models, baseline migration, canon, data model) through every gate, and its mutations: the four of ADR-0050, a drifted column, a second head (spec US2, SC-002, SC-005; plan decision 8)

## Phase 3 – upstreams

- [x] T013 `contracts/upstreams.yaml` schema, `check_upstreams.py` in the common `Contract` job; `policies/auth/POLICY.md` (spec US4, FR-017; plan decisions 12, 13)
- [x] T014 `app/core/upstream.py`, `app/integrations/`, `MockTransport` tests, inbound `securitySchemes` test, golden upstreams and mutations (spec US4, FR-016, SC-003; plan decisions 8, 12)

## Phase 4 – skill, docs, register

- [x] T015 `skills/af-fastapi/` v0 and its evals; run both arms and record the result in `evals.md`; feed the findings back (spec US5, FR-018, SC-004; plan decision 19)
- [x] T016 Upstream-drift job (spec US5; plan decision 19)
- [x] T017 `docs/tech.md`, `docs/structure.md`, `stacks/README.md`, `AGENTS.md` checks; FR-39, FR-40, NFR-11; roadmap row US-04 (spec FR-021; plan decision 20)
- [x] T018 Update the branch with T-04 (#167) on develop (merge, coordinator's rule); the coverage script passes for `fastapi` (spec SC-005)
- [x] T019 Run the checks of `AGENTS.md`, the template smoke for the three combinations and the mutations (spec SC-001–SC-006)
- [x] T020 Record R1-2 and R2-1 (moved from #162) as resolved on #195 with plan decision 17's reason (spec Clarifications)
