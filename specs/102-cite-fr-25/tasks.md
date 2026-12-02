# Tasks: Cite FR-25 instead of the deprecated FR-19 outside docs/

**Input**: [spec.md](spec.md), [plan.md](plan.md)

- [x] T001 [US1] `scripts/tests/test_deprecated_citations.py`; run it and record that it fails on `develop` (SC-001). Red at f709604: 12 locations (FR-19 in the 11 of #102 that the rule reaches, `core FR-21` in `test_core_citations.py:62`); green after 8f6723c
- [x] T002 [US1] FR-19 → FR-25 in the locations of #102, FR-21 → FR-27 in the sample text of `test_core_citations.py`; `uv run generator/factory_sync.py` (FR-001, FR-002)
- [ ] T003 Checks of `AGENTS.md`; `af-code-review`; `af-pr`
