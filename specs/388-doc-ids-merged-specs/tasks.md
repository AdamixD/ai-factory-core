# Tasks: Document IDs on merged specs

**Input**: [spec.md](spec.md), [plan.md](plan.md)

- [x] T001 The cases of US1 and US2 in `scripts/tests/test_check_doc_ids.py`; run them on `develop` and record that they fail (red; spec SC-001)
- [x] T002 `scripts/ci/check_doc_ids.py`: `--base`, the specs new or changed against the merge base, the suffix ` (ai-factory-core)`, exit 2 on a git failure (spec FR-001 to FR-004)
- [x] T003 Job `doc-ids` of `.github/workflows/ci.yml` and `stacks/common/managed/ci.yml`: full history and the base (spec FR-005)
- [x] T004 Docs: the docstring, `docs/tech.md`, `docs/requirements/requirements.md`, the `Checks` lines of `AGENTS.md` and the template (spec FR-006)
- [x] T005 Spec 038 of formula-maker in a temporary product, with and without a base (spec SC-002)
- [ ] T006 The checks of `AGENTS.md`: unit and shell tests, generator tests, `factory_sync --check`, the init smoke and the template smoke of `react` (spec SC-003)
- [ ] T007 The review round (`af-code-review`)

## Notes

- T001: on `develop` (`7ce7c7c`) 6 of the new cases fail: the merged spec, the new spec with known IDs,
  the merge ref and the unknown base (`--base` is not read), the new spec judged alone, and the
  suffix ` (ai-factory-core)`.
- T005: the fixed check on formula-maker's `develop` and on the head of formula-maker#62, with
  `--base origin/develop` and without, and on report-service's `develop`: `[ok] specs`.
