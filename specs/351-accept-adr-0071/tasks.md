# Tasks: Accept ADR-0071, CR-010 and FR-43, deprecate FR-30

**Input**: [spec.md](spec.md), [plan.md](plan.md)

- [x] T001 Statuses of ADR-0071, CR-010, FR-30 and FR-43 (spec FR-001; plan decision 1)
- [x] T002 Citations of FR-30 outside `docs/` and `specs/` → FR-43, then `factory_sync` (spec FR-002; plan decision 2)
- [x] T003 Living descriptions in `docs/` → FR-43 (spec FR-002; plan decision 3)
- [x] T004 Roadmap: T-36 and the `done` states (spec FR-003; plan decision 4)
- [x] T005 Checks (spec SC-001; plan decision 5)

## Recorded checks (2026-12-08)

- AC US1/1: `check_doc_ids.py` ok; ADR-0071, CR-010 and FR-43 read `accepted` and FR-30
  `deprecated (→ FR-43)` in their files.
- AC US1/2: `test_deprecated_citations.py` passes; `git grep -w FR-30` outside `docs/` and `specs/`
  leaves only test data in `scripts/tests/test_check_review_record.py`.
- AC US1/3: `factory_status.py --json` lists none of ADR-0071, CR-010 and FR-43 in `decisions`.
