# Tasks: Document IDs on merged specs

**Input**: [spec.md](spec.md), [plan.md](plan.md)

- [ ] T001 The cases of US1 and US2 in `scripts/tests/test_check_doc_ids.py`; run them on `develop` and record that they fail (red; spec SC-001)
- [ ] T002 `scripts/ci/check_doc_ids.py`: `--base`, the specs new or changed against the merge base, the suffix ` (ai-factory-core)`, exit 2 on a git failure (spec FR-001 to FR-004)
- [ ] T003 Job `doc-ids` of `.github/workflows/ci.yml` and `stacks/common/managed/ci.yml`: full history and the base (spec FR-005)
- [ ] T004 Docs: the docstring, `docs/tech.md`, `docs/requirements/requirements.md`, the `Checks` lines of `AGENTS.md` and the template (spec FR-006)
- [ ] T005 Spec 038 of formula-maker in a temporary product, with and without a base (spec SC-002)
- [ ] T006 The checks of `AGENTS.md`: unit and shell tests, generator tests, `factory_sync --check`, the init smoke and the template smoke of `react` (spec SC-003)
- [ ] T007 The review round (`af-code-review`)
