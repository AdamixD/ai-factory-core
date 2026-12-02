# Tasks: Work item types – epic, user story, bug and task

**Input**: [spec.md](spec.md), [plan.md](plan.md)

- [x] T001 [US1] `roadmap-format.md`: `T-<nn>`, ID → issue type, epic row in Now and its state, P2/P3 as tasks, example (FR-001, FR-004)
- [x] T002 [US1] `check_roadmap.py`: `T-<nn>`, rules 8–10 (`## Done`), `current_epic`; tests in `scripts/tests/test_check_roadmap.py` (FR-002)
- [x] T003 [US4] `factory_status.py`: `roadmap.ready` without epics, `roadmap.epic`, `github.open_bugs`, gates `issue-type-mismatch` and `issue-parent-mismatch`; tests (FR-006)
- [ ] T004 [US2, US3] `gh_stub.py`: `--type`, `--parent`, unknown type refused, `issue edit`, `issueType`/`parent` fields (FR-010)
- [ ] T005 [US2] Fixture states: epic rows, `T-` items, typed seeded issues, owner without Epic
- [ ] T006 [US2] `af-roadmap` SKILL.md: epic row, one proposal with types and parent, fallback, P2/P3 tasks, roadmap wins (FR-003, FR-004)
- [ ] T007 [US3] `af-triage` SKILL.md: FR or NFR, Bug, Task, `gh issue edit`, fallback title (FR-005)
- [ ] T008 [US5] `af-requirements` step 8: Task issue for P0 work (FR-008)
- [ ] T009 [US4] `af-factory` SKILL.md and references `status.md`, `paths.md`: epic, open bugs, gates (FR-006, FR-007)
- [ ] T010 [US6] Issue forms and config in core and `stacks/common/template/`; init smoke (FR-009)
- [ ] T011 [US7] GLOSSARY, core and template `AGENTS.md`, core `docs/roadmap.md`, `docs/runbooks/issue-types.md`, `docs/tech.md`, `docs/structure.md` (FR-011)
- [ ] T012 [US7] Change request and new FR rows replacing FR-14 and FR-21 via `af-requirements` (FR-012)
- [ ] T013 `uv run generator/factory_sync.py`
- [ ] T014 Evals: update `en-issues-after-yes` and triage expectations; new `pl-p2-epic-tasks`, `en-defect-nfr`, `en-open-bugs`; run all evals of `af-roadmap`, `af-triage`, `af-factory`; results in `evals-results.md` (SC-001)
- [ ] T015 Every check in `AGENTS.md` (SC-002); review with `af-code-review`; `af-pr`
