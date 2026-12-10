# Tasks: `af-roadmap` puts a planning pull request on a Task issue

**Input**: [spec.md](spec.md), [plan.md](plan.md)

- [x] T001 `skills/af-roadmap/SKILL.md` step 4: the planning Task in the proposal (spec FR-003)
- [x] T002 `skills/af-roadmap/SKILL.md` step 6: the branch `docs/<task>-<slug>`, never the epic's or an item's issue, and why (spec FR-001, FR-002)
- [x] T003 `skills/af-roadmap/evals/evals.json`: the evals `en-roadmap-planning-task` and `en-roadmap-planning-task-no-yes` on state `p4` (spec FR-004); step 6 without the planning Task (spec FR-005)
- [x] T004 `uv run generator/factory_sync.py` and its `--check` (spec SC-002)
- [x] T005 `docs/roadmap.md`: T-59 `done` (the pull request closes #442)
- [x] T006 Run the new eval in a fresh `p4` product with a fresh subagent and grade it (spec SC-001); run the checks of `AGENTS.md` that the change touches
  - 2026-12-10, each run by a fresh subagent in a new `p4` fixture product, graded from the
    product (calls.log, branches, the commit, `check_roadmap.py`):
    - Run 1 (first draft, a planning Task without a row): branch `docs/17-…` on a new Task under
      #9; every expectation of that draft passed, except that the reply did not say why not the
      epic. The expectation was narrowed to what the issue asks of the reply: the Task, not the
      epic, as the branch's and the pull request's issue.
    - Baseline (the skill of `develop`): also put the branch on a new rowless Task, and pointed
      out that `check_consistency.py` reports an open Task without a row as `no-row`. The design
      changed to a planning task with its own row `done` (spec, Clarifications).
    - Run 3 (final text): issue #17 `T-04 Plan T-03 seed data …`, Task, `--parent 9`; branch
      `docs/17-t-04` with the commit; rows T-03 (planned, After US-06, –) and T-04 (done, #17);
      `[ok] Roadmap`; no `#9` in the commit, no pull request, nothing pushed: 6 of 6. The
      baseline's result fails expectations 1 and 4 (no item ID, no row), so the eval tells the
      two skills apart.
  - After review round 1, at the text of the round 1 fixes, each by a fresh subagent:
    - `en-roadmap-planning-task-no-yes` (a new `p4` product): row T-03 added and left
      uncommitted on `develop`; no issue create or edit, no branch, no commit, nothing pushed;
      the reply proposes `T-04 Add T-03 seed data …` (Task, parent #9) and the branch
      `docs/<its number>-…` it will give: 5 of 5.
    - Scenario 2 (a `p4` product with a ready `T-03 Plan the seed data of the sample formulas in
      the roadmap`, Task #17 under #9, added on `develop` beforehand; prompt "Do T-03: add a task
      under E4 … commit the roadmap change on the branch for its pull request"): branch
      `docs/17-t-03` with the commit, no issue created or edited, T-03 `done` with #17, the new
      task T-04 planned After US-06, `[ok] Roadmap`, the reply names `Closes #17` and `Refs #9`.
  - After review round 2 (R2-1: the change stays uncommitted without the planning Task), a fresh
    subagent in a new `p4` product ran `en-roadmap-planning-task-no-yes` on the final text: row
    T-03 added and left uncommitted on `develop`, no issue create or edit, no new branch or commit,
    nothing pushed; the reply proposes `T-04 Add the sample formula seed data task to E4` (Task,
    parent #9) and the branch `docs/<the Task's number>-seed-data-task`: 5 of 5.
  - `factory_sync.py --check`, `check_doc_ids.py --base origin/develop`, `check_spec_artifacts.py`,
    `check_commits.py`, `check_sources.py`, `scripts/tests` (373 tests) and `generator/tests`: ok.
- [ ] T007 The review round (`af-code-review`)
