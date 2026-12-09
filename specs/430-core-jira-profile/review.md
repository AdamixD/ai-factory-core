# Review record: 430-core-jira-profile

## Round 1 – 2026-12-09 – `1fd3962`

Axes: spec, standards

Reviewers: subagent, claude-opus-5-5

| ID | Severity | Axis | Location | Cites | Finding | Status |
|---|---|---|---|---|---|---|
| R1-1 | P1 | spec | scripts/tests/test_core_jira_profile.py:46 | AC US3/1 | No test for acceptance scenario US3/1: with a token, the dry-run `bootstrap` of core reads project `AF` and writes nothing; only the no-token case (US3/2) is tested, though the fake Jira of spec 424 allows it. | fixed in `a8cd6bc` |
| R1-2 | P2 | spec | scripts/tests/test_core_jira_profile.py:34 | SC-001 | T002 and the plan say both readers are pinned to `jira`, but the test uses only the bot's reader; the generator's `load_profile` is not asserted (only CI `Generated files` validates it). | fixed in `a8cd6bc` |
| R1-3 | P2 | spec | docs/roadmap.md:52 | SC-004 | T-50's Notes still mention "a public repository with fictitious data", against SC-004's literal criterion. | fixed in `a8cd6bc` |
| R1-4 | P3 | standards | scripts/tests/test_core_jira_profile.py:50 | – | `test_core_has_no_tracker_sync_workflow_yet` repeats the assertion of `scripts/tests/test_tracker_sync_workflow.py:110`; stage 2 would have to change both. | fixed in `a8cd6bc` |
| R1-5 | P3 | standards | docs/tech.md:771 | – | "its `bootstrap` runs locally until stage 2, after US-36, copies the workflow into core" is hard to parse. | fixed in `a8cd6bc` |
| R1-6 | P3 | spec | docs/runbooks/jira-overlay.md:91 | FR-003 | Step 4 still sends a trial "before any repository has the overlay" to a scratch `--root`; core's own profile now holds the block and the new section uses `--root .`. | fixed in `a8cd6bc` |

Verdict: blocked

## Round 2 – 2026-12-09 – `a8cd6bc`

Axes: spec, standards

Reviewers: subagent, claude-opus-5-5

| ID | Severity | Axis | Location | Cites | Finding | Status |
|---|---|---|---|---|---|---|
| R2-1 | P3 | spec | specs/430-core-jira-profile/tasks.md:14 | – | T002 contradicts itself: its first clause still says the scripts test checks "the generator's loader and `tracker_sync.py --print-tracker` both", though the generator's loader is tested in `generator/tests/test_core_jira_profile.py`. | fixed in `4178e50` |

Verdict: pass with remarks

## Round 3 – 2026-12-09 – `95c4f34`

Axes: spec, standards

Reviewers: subagent, claude-opus-5-5

No findings.

Verdict: pass
