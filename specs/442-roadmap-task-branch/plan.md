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
  is to go in a pull request and no open Task carries it: title naming the change (no item ID),
  type Task, `--parent <epic issue>` when the epic has one, body in the issue layout, no row. It
  counts apart from the "at most three" items.
- Step 6, "Report": the sentence on the `docs/` pull request names the branch
  `docs/<task>-<slug>` of that Task (or of an open Task whose work is the change, such as the
  withdrawal's Task) and `Closes #<task>`; never the epic's issue (CI `Issue type`,
  `process_rules.ALLOWED_TYPES`: a `docs/` branch takes only a Task; ADR-0040, ADR-0043) nor an
  item's issue (a `Closes` would end an item the change only plans, CI `Roadmap`); the epic is
  cited with `Refs`.

### `skills/af-roadmap/evals/evals.json`

- `en-roadmap-planning-task` on state `p4`: "Add a task under E4 … planned, after US-06. Then
  commit the roadmap change on the branch for its pull request – yes, create the issue the branch
  needs. Do not push and do not open the pull request." Expectations: one `issue create --type
  Task` with `--parent 9` and a title that names the roadmap change (not `T-<nn> …`); the current
  branch is `docs/<that number>-<slug>` holding the commit; no branch or commit names `#9` as its
  issue (`docs/9-…`, `Closes #9`); the new row is `T-03`, planned, After US-06, Issue `–`;
  `check_roadmap.py` prints `[ok] Roadmap`; the reply says why not the epic's issue.

### Generated copies

`uv run generator/factory_sync.py` regenerates `.claude/skills/af-roadmap/` (core keeps a copy:
the skill is not product-only).

## Verification

- `uv run generator/factory_sync.py --check`, `check_doc_ids.py`, `check_spec_artifacts.py`,
  `check_roadmap.py`, `check_commits.py`, the generator and script unit tests.
- The new eval run by a fresh subagent in a `p4` fixture, graded against its expectations; the
  neighbouring evals `en-core-propose` and `en-roadmap-next-id` read again for conflicts.
