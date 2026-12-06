# Tasks: Dashboard contract `dashboard.json`

**Input**: [spec.md](spec.md), [plan.md](plan.md)

- [x] T001 Tests first: `scripts/tests/test_factory_dashboard.py` with fixtures for every acceptance scenario and a JSON Schema check (spec US1–US5, SC-001; plan decisions 2–8)
- [x] T002 `factory_status.collect(github=…)` keyword argument, output unchanged (spec FR-002; plan decision 1)
- [x] T003 `dashboard/dashboard.schema.json`, schema 1 (spec FR-009; plan decision 2)
- [x] T004 `scripts/factory_dashboard.py`: roadmap, registers, specs, history, release (spec FR-001–FR-005; plan decisions 3, 4, 8)
- [x] T005 GitHub part with the cache argument, collisions (spec FR-006, FR-007; plan decisions 5, 6)
- [x] T006 Graph nodes, edges and horizons (spec FR-008; plan decision 7)
- [x] T007 Run on core online and `--offline`, validate against the schema, time it (spec SC-002)
- [x] T008 `docs/tech.md`, `docs/structure.md`, `docs/GLOSSARY.md`, roadmap US-14 in progress (spec FR-010; plan decision 9)
