# Review record: 523-jira-description

## Round 1 – 2026-12-10 – `ecc43fac`

Axes: spec, standards

Reviewers: subagent, claude-opus-5-5

| ID | Severity | Axis | Location | Cites | Finding | Status |
|---|---|---|---|---|---|---|
| R1-1 | P0 | spec | scripts/tracker_sync.py:2442 | FR-009, AC US2/4 | The backfill treats any description containing "Mirrored by tracker-sync from " as the bot's text: a person's text added around the old sentence is overwritten without a comment. | open |
| R1-2 | P1 | spec | docs/runbooks/jira-overlay.md:313 | II, FR-009 | The runbook, ADR-0102 and the plan say the first `full` run backfills; any first run does (usually `project` after the sync's push), so the advised dry-run comes too late. | open |
| R1-3 | P1 | spec | specs/523-jira-description/plan.md:94 | AC US3/4, FR-014 | No test or recorded check verifies that the issue forms name both limits and that `af-roadmap` and `af-triage` paraphrase within 30,000 characters. | open |
| R1-4 | P2 | standards | scripts/tracker_sync.py:1569 | – | The converter's fallback catches broad exceptions silently: a converter bug only degrades descriptions, unreported and untested. | open |
| R1-5 | P2 | standards | scripts/ci/check_consistency.py:62 | – | `BODY_MAX` repeats `tracker_sync.BODY_MAX` without an equality test; `INTAKE_LABEL` is unused (the jq string hardcodes it). | open |
| R1-6 | P3 | standards | scripts/tracker_sync.py:1554 | – | `MD_QUOTE_CHILDREN` and `MD_ITEM_CHILDREN` are the same set; a no-op list comprehension in the fallback. | open |
| R1-7 | P3 | standards | scripts/tests/test_tracker_sync_description.py:307 | – | The wall-clock bound of 2 s can flake on a busy runner; `time` imported inside the test. | open |
| R1-8 | P3 | standards | scripts/tests/test_tracker_sync_description.py:346 | – | `Described.entry` and `Described.old_sentence` repeat the loop over the register's properties. | open |
| R1-9 | P3 | spec | specs/523-jira-description/spec.md:251 | III | Sources gives FR-57 as accepted; the register says implemented. | open |
| R1-10 | P3 | spec | docs/adr/ADR-0102-tracker-sync-owns-the-jira-description-which-mirrors-the-issue-body-and-a-persons-edit-becomes-a-comment.md:95 | – | More Information names "a new FR row" instead of FR-62 and CR-023. | open |

Verdict: blocked
