# Tasks: Work item types – epic, user story, bug and task

**Input**: [spec.md](spec.md), [plan.md](plan.md)

- [x] T001 [US1] `roadmap-format.md`: `T-<nn>`, ID → issue type, epic row in Now and its state, P2/P3 as tasks, example (FR-001, FR-004)
- [x] T002 [US1] `check_roadmap.py`: `T-<nn>`, rules 8–10 (`## Done`), `current_epic`; tests in `scripts/tests/test_check_roadmap.py` (FR-002)
- [x] T003 [US4] `factory_status.py`: `roadmap.ready` without epics, `roadmap.epic`, `github.open_bugs`, gates `issue-type-mismatch` and `issue-parent-mismatch`; tests (FR-006)
- [x] T004 [US2, US3] `gh_stub.py`: `--type`, `--parent`, unknown type refused, `issue edit`, `issueType`/`parent` fields (FR-010)
- [x] T005 [US2] Fixture states: epic rows, `T-` items, typed seeded issues, owner without Epic
- [x] T006 [US2] `af-roadmap` SKILL.md: epic row, one proposal with types and parent, fallback, P2/P3 tasks, roadmap wins (FR-003, FR-004)
- [x] T007 [US3] `af-triage` SKILL.md: FR or NFR, Bug, Task, `gh issue edit`, fallback title (FR-005)
- [x] T008 [US5] `af-requirements` step 8: Task issue for P0 work (FR-008)
- [x] T009 [US4] `af-factory` SKILL.md and references `status.md`, `paths.md`: epic, open bugs, gates (FR-006, FR-007)
- [x] T010 [US6] Issue forms and config in core and `stacks/common/template/`; init smoke (FR-009)
- [x] T011 [US7] GLOSSARY, core and template `AGENTS.md`, core `docs/roadmap.md`, `docs/runbooks/issue-types.md`, `docs/tech.md`, `docs/structure.md` (FR-011)
- [x] T012 [US7] Change request and new FR rows replacing FR-14 and FR-21 via `af-requirements` (FR-012)
- [x] T013 `uv run generator/factory_sync.py`
- [x] T014 Evals: update `en-issues-after-yes` and triage expectations; new `pl-p2-epic-tasks`, `en-defect-nfr`, `en-open-bugs`; run all evals of `af-roadmap`, `af-triage`, `af-factory`; results in `evals-results.md` (SC-001)
- [x] T016 [US4] `factory_status.py`: `af-prototype` for a ready task at P2; `reason` for a failed `gh issue view` (FR-004, FR-006)
- [x] T017 [US2] `af-prototype` acceptance gate at P2 through the epic's task (FR-004)
- [ ] T015 Every check in `AGENTS.md` (SC-002); review with `af-code-review`; `af-pr`
- [ ] T018 [US6] After the merge: `repository.issueTemplates { type }` and one issue opened through a form (ADR-0043 Confirmation); result in #106, or a follow-up pull request removing `type:`
