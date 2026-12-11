# Review record: 493-done-resolution

## Round 1 – 2026-12-10 – `eaf52328`

Axes: spec, standards

Reviewers: subagent, claude-opus-5-5

| ID | Severity | Axis | Location | Cites | Finding | Status |
|---|---|---|---|---|---|---|
| R1-1 | P3 | spec | specs/493-done-resolution/plan.md:42 | tasks.md T008 | The "Validation" rows still say `pending` and T008 is not checked off. | fixed in `dfcf0aa2` |
| R1-2 | P3 | standards | scripts/tracker_sync.py:615 | – | `_keys(..., 1000)` returns at most 1000 keys, so exactly 1000 unresolved tickets also print "1000+". | fixed in `dfcf0aa2` |
| R1-3 | P3 | standards | scripts/tracker_sync.py:549 | – | `_keys` repeats the paging loop of `Projection._search_jql` and leaves out `response.cause` in its "cannot search the tickets" message. | fixed in `dfcf0aa2` |

Verdict: pass with remarks

## Round 2 – 2026-12-10 – `dfcf0aa2`

Axes: spec, standards

Reviewers: subagent, claude-opus-5-5

| ID | Severity | Axis | Location | Cites | Finding | Status |
|---|---|---|---|---|---|---|
| R2-1 | P2 | standards | scripts/tests/test_tracker_sync.py:481 | – | `test_the_count_of_unresolved_tickets_is_capped` cannot catch the off-by-one R1-2 fixed: "more than 4 ticket(s) with af-demo" contains "4 ticket(s) with af-demo". | fixed in `549e9e95` |
| R2-2 | P3 | standards | scripts/tracker_sync.py:550 | – | The generator `_jql_pages` has no return type annotation. | fixed in `549e9e95` |

Verdict: pass with remarks

## Round 3 – 2026-12-10 – `549e9e95`

Axes: spec, standards

Reviewers: subagent, claude-opus-5-5

No findings.

Verdict: pass
