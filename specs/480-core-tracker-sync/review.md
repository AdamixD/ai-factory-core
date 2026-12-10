# Review record: 480-core-tracker-sync

## Round 1 – 2026-12-10 – `bd06174f`

Axes: spec, standards

Reviewers: subagent, claude-opus-5-5

| ID | Severity | Axis | Location | Cites | Finding | Status |
|---|---|---|---|---|---|---|
| R1-1 | P1 | spec | docs/runbooks/jira-overlay.md:135 | AC US4/1 | Acceptance scenario US4/1 has no test and no recorded check, and steps 2–4 of the merge do not name who takes them; only the opening sentence names the maintainer. | open |
| R1-2 | P3 | spec | docs/runbooks/jira-overlay.md:156 | FR-005 | "`bootstrap` without `--dry-run` in Actions (step 4 above)" reads as step 4 of the list just above (remove the reviewer); name section 4 and give its dispatch command. | open |
| R1-3 | P3 | spec | specs/480-core-tracker-sync/tasks.md:9 | – | T001 and T011 are open although plan.md says the IDs are confirmed and the roadmap marks T-70 done. | open |

Verdict: blocked
