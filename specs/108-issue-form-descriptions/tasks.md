# Tasks: Issue form field descriptions keep their placeholders

**Input**: [spec.md](spec.md), [plan.md](plan.md)

- [x] T001 [US1] `scripts/tests/test_issue_forms.py`; run it and record that it fails on the current forms (SC-001). Red at c39d893: `.github/ISSUE_TEMPLATE/task.yml:9` (`T-<nn>`) and `user-story.yml:9` (`US-<nn>`); green after 1cfec73
- [x] T002 [US1] Code spans for `T-<nn>` and `US-<nn>` in the field descriptions of `task.yml` and `user-story.yml`, core and template (FR-001, FR-002)
- [ ] T003 Checks of `AGENTS.md`; `af-code-review`; `af-pr`
