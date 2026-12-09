# Review record: 429-tracker-sync-projection

## Round 1 – 2026-12-09 – `a662da0`

Axes: spec, standards

Reviewers: subagent, claude-opus-5-5

| ID | Severity | Axis | Location | Cites | Finding | Status |
|---|---|---|---|---|---|---|
| R1-1 | P0 | spec | scripts/tracker_sync.py:879 | AC US2/8, FR-006, ADR-0081 | An `E` row `done` whose issue is still open goes through `of_issue(row.issue, "In Progress")`, so the Epic is In Progress, not Done, unless all its items are Done; the spec's Edge Cases line ("A `US-` or `E` row `done` whose issue is still open: the issue decides") contradicts AC US2/8 and ADR-0081, and no test covers the "`E` row `done`" branch. | open |
| R1-2 | P1 | standards | scripts/tracker_sync.py:994 | FR-004, FR-015, spec Edge Cases | `Register.parts` keeps every alarm in part 1's meta and splits only the tickets (and keeps one ticket in a part even with a negative budget), so many alarms push part 1 past 32 KB: `set_user_property` answers 400, the run exits 2 instead of listing its alarms, and every later run fails the same way. | open |
| R1-3 | P1 | spec | scripts/tracker_sync.py:1043 | FR-012, AC US4/2, spec Edge Cases | The relabel cannot be resumed: `run()` records the new label in the register in its `finally` even after an error or a refused edit, so the next run has no `relabel_from` and tickets not yet relabelled keep the old label (`full` adds the new one, called "restored" with a comment, but never removes the old). | open |
| R1-4 | P2 | spec | scripts/tracker_sync.py:789 | FR-001, Clarifications | `Git.tags`, `first_tag` and `branches` ignore git's return code (a failure reads as "no tags", so a released issue becomes Done instead of Ready for Deployment); a failing `git show <develop>:docs/roadmap.md` falls back to the working tree (main's roadmap after a push to `main`), contrary to the docstring; a missing roadmap is only a warning. FR-001 asks for exit 2. | open |
| R1-5 | P2 | standards | scripts/tracker_sync.py:1153 | – | The ownership check exists in `_reconcile` and `_examine`; in `full` a registered ticket now registered to another repository raises two alarms with different wording for one cause, and the test only checks `any(...)`. | open |
| R1-6 | P2 | spec | scripts/tracker_sync.py:1061 | FR-007, ADR-0081 | Monotonic Done forces `item.state = DONE` but keeps the computed resolution and reason (None after a reopen), so a ticket moved out of Done by a person is moved back with no resolution and no comment. | open |
| R1-7 | P2 | spec | scripts/tests/test_tracker_sync_projection.py:503 | AC US5/2 | No test checks that an alarm is listed in the job summary (`**Alarms**` in `GITHUB_STEP_SUMMARY`); the summary test covers only a run without alarms. | open |
| R1-8 | P3 | standards | scripts/tracker_sync.py:1096 | – | `keys = {entry.get("k"): ref …}` builds a dict whose values are never used; a set would do. | open |

Verdict: blocked
