# Review record: 523-jira-description

## Round 1 – 2026-12-10 – `ecc43fac`

Axes: spec, standards

Reviewers: subagent, claude-opus-5-5

| ID | Severity | Axis | Location | Cites | Finding | Status |
|---|---|---|---|---|---|---|
| R1-1 | P0 | spec | scripts/tracker_sync.py:2442 | FR-009, AC US2/4 | The backfill treats any description containing "Mirrored by tracker-sync from " as the bot's text: a person's text added around the old sentence is overwritten without a comment. | fixed in `9a7dd72f` |
| R1-2 | P1 | spec | docs/runbooks/jira-overlay.md:313 | II, FR-009 | The runbook, ADR-0102 and the plan say the first `full` run backfills; any first run does (usually `project` after the sync's push), so the advised dry-run comes too late. | fixed in `9a7dd72f` |
| R1-3 | P1 | spec | specs/523-jira-description/plan.md:94 | AC US3/4, FR-014 | No test or recorded check verifies that the issue forms name both limits and that `af-roadmap` and `af-triage` paraphrase within 30,000 characters. | fixed in `9a7dd72f` |
| R1-4 | P2 | standards | scripts/tracker_sync.py:1569 | – | The converter's fallback catches broad exceptions silently: a converter bug only degrades descriptions, unreported and untested. | fixed in `9a7dd72f` |
| R1-5 | P2 | standards | scripts/ci/check_consistency.py:62 | – | `BODY_MAX` repeats `tracker_sync.BODY_MAX` without an equality test; `INTAKE_LABEL` is unused (the jq string hardcodes it). | fixed in `9a7dd72f` |
| R1-6 | P3 | standards | scripts/tracker_sync.py:1554 | – | `MD_QUOTE_CHILDREN` and `MD_ITEM_CHILDREN` are the same set; a no-op list comprehension in the fallback. | fixed in `9a7dd72f` |
| R1-7 | P3 | standards | scripts/tests/test_tracker_sync_description.py:307 | – | The wall-clock bound of 2 s can flake on a busy runner; `time` imported inside the test. | fixed in `9a7dd72f` |
| R1-8 | P3 | standards | scripts/tests/test_tracker_sync_description.py:346 | – | `Described.entry` and `Described.old_sentence` repeat the loop over the register's properties. | fixed in `9a7dd72f` |
| R1-9 | P3 | spec | specs/523-jira-description/spec.md:251 | III | Sources gives FR-57 as accepted; the register says implemented. | fixed in `9a7dd72f` |
| R1-10 | P3 | spec | docs/adr/ADR-0102-tracker-sync-owns-the-jira-description-which-mirrors-the-issue-body-and-a-persons-edit-becomes-a-comment.md:95 | – | More Information names "a new FR row" instead of FR-62 and CR-023. | fixed in `9a7dd72f` |

Verdict: blocked

## Round 2 – 2026-12-10 – `9a7dd72f`

Axes: spec, standards

Reviewers: subagent, claude-opus-5-5

| ID | Severity | Axis | Location | Cites | Finding | Status |
|---|---|---|---|---|---|---|
| R2-1 | P0 | spec | scripts/tracker_sync.py:1506 | FR-009, AC US2/4 | `_bot_text` takes any one-paragraph description starting with the bot's mark as the old sentence alone: text a person typed in the same paragraph (or after a line break), or inside the footer paragraph, is overwritten at the backfill without a comment. | fixed in `f91ccba2` |
| R2-2 | P1 | standards | scripts/tracker_sync.py:2443 | – | The run's warning for a body the converter cannot convert has no test: a broken wiring of `failed` or of the warning would pass. | fixed in `f91ccba2` |
| R2-3 | P3 | standards | scripts/tracker_sync.py:1509 | – | `_bot_text` repeats the start of `FOOTER` as a literal that can drift from it. | fixed in `f91ccba2` |
| R2-4 | P3 | spec | scripts/tracker_sync.py:2443 | – | The converter-failure warning is in `docs/tech.md` but in no FR, plan row or task. | fixed in `f91ccba2` |

Verdict: blocked

## Round 3 – 2026-12-10 – `f91ccba2`

Axes: spec, standards

Reviewers: subagent, claude-opus-5-5

| ID | Severity | Axis | Location | Cites | Finding | Status |
|---|---|---|---|---|---|---|
| R3-1 | P1 | spec | scripts/tracker_sync.py:1548 | FR-009, AC US2/4 | `OLD_SENTENCE` accepts any text inside the origin's parentheses (and any Ref): text a person typed there passes as the bot's sentence and is overwritten at the backfill without a comment. | fixed in `154b3ac1` |

Verdict: blocked

## Round 4 – 2026-12-10 – `154b3ac1`

Escalated: Zgoda na rundy 4–5 (Recommended)

Scope: narrow

Axes: spec, standards

Reviewers: subagent, claude-opus-5-5

No findings.

Verdict: pass
