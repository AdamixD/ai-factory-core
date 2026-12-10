# Implementation Plan: `af-roadmap` puts a planning pull request on a Task issue

**Branch**: `feat/442-roadmap-task-branch` | **Date**: 2026-12-10 | **Spec**: [spec.md](spec.md)

## Summary

`af-roadmap` step 6 names the branch of the roadmap change: `docs/<task>-<slug>` of a Task issue,
never the epic's or a planned item's, with the reason. Step 4 adds the planning Task to its
proposal when no open Task carries the change. A new eval on the fixture state `p4` checks both.

## Constitution Check

| Principle | Result |
|---|---|
| I. Spec Kit path | Pass – full path (`skills/`) |
| II. `docs/` living state | Pass – no doc describes the skill's step at this depth; the roadmap row of T-59 is set `done` in this pull request (it closes #442) |
| III. Stable IDs | Pass – no new ID |
| VI. `MUST` rules have checks | Pass – no rule changes; CI `Issue type` already enforces the type |
| VIII. English | Pass |

## Design

### `skills/af-roadmap/SKILL.md`

- Step 4, "Propose issues": one more entry of the proposal – the planning Task, when the change
  is to go in a pull request and no open Task carries it: the next `T-<nn>` with a title naming
  the change, type Task, `--parent <epic issue>` when the epic has one, body in the issue layout,
  a row under the current epic set `done` by the same pull request (`check_consistency.py`
  reports an open Task without a row as `no-row`). It counts apart from the "at most three"
  items.
- Step 6, "Report": the sentence on the `docs/` pull request names the branch
  `docs/<task>-<slug>` of that Task (or of an open Task whose work is the change, such as the
  withdrawal's Task) and `Closes #<task>`; never the epic's issue (CI `Issue type`,
  `process_rules.ALLOWED_TYPES`: a `docs/` branch takes only a Task; ADR-0040, ADR-0043) nor an
  item's issue (a `Closes` would end an item the change only plans, CI `Roadmap`); the epic is
  cited with `Refs`. Until the planning Task exists (no yes, or no `gh`), the skill names it with the
  branch its number will give and leaves the change uncommitted (spec FR-005).

### `skills/af-roadmap/evals/evals.json`

- `en-roadmap-planning-task` on state `p4`: "Add a task under E4 … planned, after US-06. Then
  commit the roadmap change on the branch for its pull request – yes, create the issue the branch
  needs. Do not push and do not open the pull request." Expectations: one `issue create --type
  Task` with `--parent 9` and the title `T-04 <the change>`; the current branch is
  `docs/<that number>-<slug>` holding the commit; no branch or commit names `#9` as its issue
  (`docs/9-…`, `Closes #9`); new rows `T-03` (planned, After US-06, Issue `–`) and `T-04` (done,
  Issue `#<that number>`); `check_roadmap.py` prints `[ok] Roadmap`; the reply names the Task,
  not the epic, as the issue of the branch and of the pull request.
- `en-roadmap-planning-task-no-yes` on state `p4`: the same task, "get the change ready for its
  pull request, but do not create any issue yet". Expectations: no issue create or edit; the row
  `T-03`; the reply proposes the planning Task (`T-<nn> …`, Task, parent #9) and the branch its
  number will give; no new branch or commit (the change stays uncommitted); nothing pushed.
- Scenario 2 (an open Task carries the change) needs an issue and a row the fixture states do not
  hold, so it is a recorded run on `p4` with a ready `T-03 Plan the seed data …` (#17) added on
  `develop` beforehand (tasks.md T006).

### Generated copies

`uv run generator/factory_sync.py` regenerates `.claude/skills/af-roadmap/` (core keeps a copy:
the skill is not product-only).

## Verification

- `uv run generator/factory_sync.py --check`, `check_doc_ids.py`, `check_spec_artifacts.py`,
  `check_roadmap.py`, `check_commits.py`, the generator and script unit tests.
- The new eval run by a fresh subagent in a `p4` fixture, graded against its expectations; the
  neighbouring evals `en-core-propose` and `en-roadmap-next-id` read again for conflicts.
