# Tasks: Accept ADR-0076, CR-014, FR-47 and FR-48, deprecate FR-46

**Input**: [spec.md](spec.md), [plan.md](plan.md)

- [x] T001 Statuses of ADR-0076, CR-014, FR-46, FR-47 and FR-48 (spec FR-001; plan decision 1)
- [x] T002 Citations of FR-46 outside `docs/` and `specs/` → FR-48, then `factory_sync` (spec FR-002; plan decision 2)
- [x] T003 Living descriptions in `docs/` → FR-48 (spec FR-002; plan decision 3)
- [x] T004 Roadmap: T-51 and the FR column (spec FR-002, FR-003; plan decision 4)
- [x] T005 Checks (spec SC-001; plan decision 5)

## Recorded checks (2026-12-09)

- AC US1/1: `check_doc_ids.py` ok; ADR-0076 and CR-014 read `accepted`, FR-47 and FR-48
  `implemented` and FR-46 `deprecated (→ FR-48)` in their files.
- AC US1/2: `test_deprecated_citations.py` passes; `git grep -w FR-46` outside `docs/` and `specs/`
  finds nothing.
- AC US1/3: `check_consistency.py --json` on this branch against core's GitHub lists one drift,
  `issue-open T-51` (#420 closes when this pull request merges), and none of ADR-0076, CR-014,
  FR-47 and FR-48; on `develop` before this change it listed the four as `unparked`.
  `factory_status.py --json` lists no pending decision.
