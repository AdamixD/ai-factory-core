# Tasks: ADR and FR register – requirement statuses, CR-011, T-38's records and core's product description

**Input**: [spec.md](spec.md), [plan.md](plan.md)

- [x] T001 Statuses of the D4 rows with their evidence (spec FR-001; plan decision 1)
- [x] T002 CR-011, FR-44, FR-45, FR-03 and FR-10 deprecated, their citations moved (spec FR-002; plan decision 2)
- [x] T003 ADR-0072, CR-012, FR-46 accepted, FR-43 deprecated, its citations moved, then `factory_sync` (spec FR-003; plan decision 3)
- [x] T004 `docs/product.md` in the product format (spec FR-004; plan decision 4)
- [x] T005 Roadmap: T-37, T-38, T-24 (spec FR-005; plan decision 5)
- [x] T006 The maintainer's confirmation of every status change in this session (spec FR-006; plan decision 6)
- [x] T007 Checks and every suite (spec SC-001, SC-002; plan decision 6)

## Recorded checks (2026-12-08)

- AC US1/1: `check_doc_ids.py` ok; the eleven rows read `implemented`, FR-37 and FR-38 `accepted`;
  each evidence spec directory of plan decision 1 exists on `develop` and its pull request is merged.
- AC US1/2: `python3 scripts/factory_status.py --json --offline` shows `decisions` as
  `{'adrs': [], 'requirements': []}`.
- AC US2/1, AC US2/2: CR-011 `accepted`, FR-03 `deprecated (→ FR-44)`, FR-10 `deprecated (→ FR-45)`;
  `test_deprecated_citations.py` and `check_roadmap.py` pass.
- AC US3/1, AC US3/2: ADR-0072 `accepted` in its file and index, CR-012 `accepted`, FR-46
  `implemented`, FR-43 `deprecated (→ FR-46)`; `test_deprecated_citations.py` passes.
- AC US4/1: `docs/product.md` read against `skills/af-grilling/references/product-format.md`: a title
  line, Problem, Users (table), North Star and input metrics, Goals G-1 to G-6, Scope, Non-goals (with
  the hosting non-goal), Constraints, Links and Sources are present; no feature list; 64 lines.
