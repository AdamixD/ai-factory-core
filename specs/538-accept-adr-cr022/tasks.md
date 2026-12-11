# Tasks: Accept ADR-0097 to ADR-0099, ADR-0101 and CR-022, deprecate FR-04 and FR-22

**Input**: [spec.md](spec.md), [plan.md](plan.md)

- [x] T001 Statuses of the four ADRs, CR-022, FR-04, FR-22, FR-59, FR-60 and FR-61 (spec FR-001; plan decision 1)
- [x] T002 Citations of FR-04 and FR-22 outside `docs/` and `specs/`, then `factory_sync` (spec FR-002; plan decision 2)
- [x] T003 Roadmap: the FR column of E1 (spec FR-002; plan decision 3)
- [x] T004 Checks (spec SC-001; plan decision 4)

## Recorded checks (2026-12-10)

- AC US1/1: `check_doc_ids.py --base origin/develop` ok; the four ADRs and CR-022 read `accepted`,
  FR-59, FR-60 and FR-61 `accepted`, FR-04 `deprecated (→ FR-59)` and FR-22 `deprecated (→ FR-60)`.
- AC US1/2: `python3 -m unittest scripts.tests.test_deprecated_citations scripts.tests.test_check_roadmap`
  passes (47 tests); `check_roadmap.py` ok; `factory_sync.py --check` ok.
