# Review record: 429-tracker-sync-projection

## Round 1 – 2026-12-09 – `a662da0`

Axes: spec, standards

Reviewers: subagent, claude-opus-5-5

| ID | Severity | Axis | Location | Cites | Finding | Status |
|---|---|---|---|---|---|---|
| R1-1 | P0 | spec | scripts/tracker_sync.py:879 | AC US2/8, FR-006, ADR-0081 | An `E` row `done` whose issue is still open goes through `of_issue(row.issue, "In Progress")`, so the Epic is In Progress, not Done, unless all its items are Done; the spec's Edge Cases line ("A `US-` or `E` row `done` whose issue is still open: the issue decides") contradicts AC US2/8 and ADR-0081, and no test covers the "`E` row `done`" branch. | fixed in `7010a8b` |
| R1-2 | P1 | standards | scripts/tracker_sync.py:994 | FR-004, FR-015, spec Edge Cases | `Register.parts` keeps every alarm in part 1's meta and splits only the tickets (and keeps one ticket in a part even with a negative budget), so many alarms push part 1 past 32 KB: `set_user_property` answers 400, the run exits 2 instead of listing its alarms, and every later run fails the same way. | fixed in `7010a8b` |
| R1-3 | P1 | spec | scripts/tracker_sync.py:1043 | FR-012, AC US4/2, spec Edge Cases | The relabel cannot be resumed: `run()` records the new label in the register in its `finally` even after an error or a refused edit, so the next run has no `relabel_from` and tickets not yet relabelled keep the old label (`full` adds the new one, called "restored" with a comment, but never removes the old). | fixed in `7010a8b` |
| R1-4 | P2 | spec | scripts/tracker_sync.py:789 | FR-001, Clarifications | `Git.tags`, `first_tag` and `branches` ignore git's return code (a failure reads as "no tags", so a released issue becomes Done instead of Ready for Deployment); a failing `git show <develop>:docs/roadmap.md` falls back to the working tree (main's roadmap after a push to `main`), contrary to the docstring; a missing roadmap is only a warning. FR-001 asks for exit 2. | fixed in `7010a8b` |
| R1-5 | P2 | standards | scripts/tracker_sync.py:1153 | – | The ownership check exists in `_reconcile` and `_examine`; in `full` a registered ticket now registered to another repository raises two alarms with different wording for one cause, and the test only checks `any(...)`. | fixed in `7010a8b` |
| R1-6 | P2 | spec | scripts/tracker_sync.py:1061 | FR-007, ADR-0081 | Monotonic Done forces `item.state = DONE` but keeps the computed resolution and reason (None after a reopen), so a ticket moved out of Done by a person is moved back with no resolution and no comment. | fixed in `7010a8b` |
| R1-7 | P2 | spec | scripts/tests/test_tracker_sync_projection.py:503 | AC US5/2 | No test checks that an alarm is listed in the job summary (`**Alarms**` in `GITHUB_STEP_SUMMARY`); the summary test covers only a run without alarms. | fixed in `7010a8b` |
| R1-8 | P3 | standards | scripts/tracker_sync.py:1096 | – | `keys = {entry.get("k"): ref …}` builds a dict whose values are never used; a set would do. | fixed in `7010a8b` |

Verdict: blocked

## Round 2 – 2026-12-09 – `7010a8b`

Axes: spec, standards

Reviewers: subagent, claude-opus-5-5

| ID | Severity | Axis | Location | Cites | Finding | Status |
|---|---|---|---|---|---|---|
| R2-1 | P2 | standards | scripts/tracker_sync.py:1012 | – | `Register.parts` counts a ticket entry as `len(value) + len(ref) + 2`, missing the `, ` separator, so a part can exceed `REGISTER_PART` by a few bytes per ticket; the docstring and docs/tech.md ("each at most 30000 bytes") state a limit the code does not keep (Jira's 32768 still leaves room). | fixed in `51f84d5` |
| R2-2 | P3 | spec | specs/429-tracker-sync-projection/plan.md:160 | plan.md | Plan step 8.3 says the register records the new label in the same run; the code keeps the old label until a run relabelled every ticket without a refusal. | fixed in `51f84d5` |
| R2-3 | P3 | spec | specs/429-tracker-sync-projection/plan.md:146 | plan.md | The plan's register shape has `alarms` only in part 1 and no `r` in a ticket entry; the code spreads tickets and alarms over all parts and keeps the resolution of a Done. | fixed in `51f84d5` |
| R2-4 | P3 | spec | scripts/tracker_sync.py:1087 | ADR-0081 | The monotonic Done rebuilds the reason as `REASON.get(resolution)`, so a `dropped` row's comment would say "(GitHub: not_planned)" although the cause was the roadmap row. | fixed in `51f84d5` |
| R2-5 | P3 | spec | scripts/tracker_sync.py:812 | FR-001 | `roadmap()` reads any non-zero `git cat-file -e` as "no roadmap", so a git failure for another reason does not stop with exit 2. | fixed in `51f84d5` |
| R2-6 | P3 | standards | scripts/tracker_sync.py:1097 | – | `label_done` is false after any refusal during a relabel, also one unrelated to the label, so one lasting refusal keeps the old label in the register and every `project` run examines every Ref. | fixed in `51f84d5` |

Verdict: pass with remarks

## Round 3 – 2026-12-09 – `51f84d5`

Axes: spec, standards

Reviewers: subagent, claude-opus-5-5

| ID | Severity | Axis | Location | Cites | Finding | Status |
|---|---|---|---|---|---|---|
| R3-1 | P1 | standards | scripts/tracker_sync.py:1083 | FR-007, AC US2/7 | The register now keeps the origin of a Done's resolution (`entry["q"]`) and a monotonic Done reuses it in the resolution comment, but no test covers that path: `test_monotonic_done_keeps_its_resolution` offers the resolution field, so no comment is written. | fixed in `f1bb5ee` |
| R3-2 | P3 | spec | scripts/tracker_sync.py:1226 | ADR-0081 | When the ticket is already Done, the register stores Jira's resolution with the computed origin, so a person's Won't Do on a `completed` issue is recorded as "Won't Do / GitHub state_reason completed"; an entry written without `q` falls back to "an earlier projection", which is neither origin `docs/tech.md` names. | deferred: #433 |
| R3-3 | P3 | standards | scripts/tracker_sync.py:1004 | – | `"parts": 999` is an unexplained placeholder that reserves room for the count of parts; a four-digit count would pass the measured size by one byte. | deferred: #433 |

Verdict: blocked

## Round 4 – 2026-12-09 – `f1bb5ee`

Escalated: Napraw, zgoda na rundy 4–5

Scope: narrow

Axes: spec, standards

Reviewers: subagent, claude-opus-5-5

No findings.

Verdict: pass

## Round 5 – 2026-12-09 – `8efe74e`

Kind: technical – ci: `test_process_rules` failed because `Git.roadmap` ran `git ls-tree --name-only` without `-z`.

Scope: narrow

Axes: spec, standards

Reviewers: subagent, claude-opus-5-5

No findings.

Verdict: pass
