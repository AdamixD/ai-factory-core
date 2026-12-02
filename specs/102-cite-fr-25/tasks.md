# Tasks: Cite FR-25 instead of the deprecated FR-19 outside docs/

**Input**: [spec.md](spec.md), [plan.md](plan.md)

- [ ] T001 [US1] `scripts/tests/test_deprecated_citations.py`; run it and record that it fails on `develop` (SC-001)
- [ ] T002 [US1] FR-19 → FR-25 in the locations of #102, FR-21 → FR-27 in the sample text of `test_core_citations.py`; `uv run generator/factory_sync.py` (FR-001, FR-002)
- [ ] T003 Checks of `AGENTS.md`; `af-code-review`; `af-pr`
