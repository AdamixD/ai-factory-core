# Tasks: Router across sessions

**Input**: [spec.md](spec.md), [plan.md](plan.md)

- [x] T001 Router: `decisions` key (proposed ADR and FR/NFR IDs), with tests in `scripts/tests/test_factory_status.py` (spec FR-001; plan 1)
- [x] T002 Router: P0b with only proposed rows names `af-requirements` with the IDs; tests (spec FR-002; plan 2)
- [x] T003 Router: a product's `docs/` branch without a roadmap names the P0 step before `af-pr`; tests (spec FR-003; plan 3)
- [x] T004 Router: pending decisions and the `docs/product.md` backfill beside the next work; tests (spec FR-004, FR-005; plan 4, 5)
- [x] T005 `scripts/next_id.py` with `scripts/tests/test_next_id.py` (stubbed `gh`, offline, open pull request heads); managed in `stacks/common/stack.yaml` (spec FR-006; plan 6, 12)
- [x] T006 Skills `af-adr`, `af-requirements`, `af-roadmap` take IDs from `next_id.py`; `af-pr` lists proposed decisions; `af-factory` names `decisions`; `AGENTS.md` ID rule (spec FR-007, FR-008; plan 7)
- [x] T007 [P] ADR-0069 and its index row (spec FR-009; plan 11)
- [x] T008 [P] `af-grilling` product format reference and product-level step; `af-requirements` change requests update `docs/product.md` (spec FR-010; plan 7, 8)
- [x] T009 [P] Bootstrap runbook asks for the visibility (spec FR-011; plan 9)
- [x] T010 [P] `af-code-review` eval fixture: `docs/product.md` without a feature list (spec FR-012; plan 10)
- [ ] T011 `af-factory` eval fixture states and evals for C-6 and pending decisions; run them (spec FR-013; plan 13)
- [x] T012 `skills/af-factory/references/status.md`, `docs/tech.md`, `docs/structure.md`, roadmap row T-22; `factory sync` (spec FR-014; plan 12)
- [x] T013 Checks of `AGENTS.md` and the init smoke (react) for the managed list
