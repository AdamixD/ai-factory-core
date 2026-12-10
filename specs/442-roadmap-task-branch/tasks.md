# Tasks: `af-roadmap` puts a planning pull request on a Task issue

**Input**: [spec.md](spec.md), [plan.md](plan.md)

- [x] T001 `skills/af-roadmap/SKILL.md` step 4: the planning Task in the proposal (spec FR-003)
- [x] T002 `skills/af-roadmap/SKILL.md` step 6: the branch `docs/<task>-<slug>`, never the epic's or an item's issue, and why (spec FR-001, FR-002)
- [x] T003 `skills/af-roadmap/evals/evals.json`: the eval `en-roadmap-planning-task` on state `p4` (spec FR-004)
- [x] T004 `uv run generator/factory_sync.py` and its `--check` (spec SC-002)
- [x] T005 `docs/roadmap.md`: T-59 `done` (the pull request closes #442)
- [ ] T006 Run the new eval in a fresh `p4` product with a fresh subagent and grade it (spec SC-001); run the checks of `AGENTS.md` that the change touches
- [ ] T007 The review round (`af-code-review`)
