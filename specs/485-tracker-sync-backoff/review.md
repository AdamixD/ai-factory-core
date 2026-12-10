# Review record: 485-tracker-sync-backoff

## Round 1 – 2026-12-10 – `d8847769`

Axes: spec, standards

Reviewers: subagent, claude-sonnet-5-5

| ID | Severity | Axis | Location | Cites | Finding | Status |
|---|---|---|---|---|---|---|
| R1-1 | P1 | standards | scripts/tests/test_tracker_sync.py:493 | AC US2/2 | The Basic case cannot fail for the decoded `user:token` or the bare token: both echoes fall past the 200-character cut, so no test covers their removal. | open |
| R1-2 | P1 | standards | scripts/tracker_sync.py:792 | AC US2/3 | No test fails without the cause suffix on GitHub's run-ending messages, the register read and write, the ticket search and the 401 of a write. | open |
| R1-3 | P3 | spec | docs/tech.md:822 | II | The sentence says every message that ends a run on a non-2xx quotes the cause; the bootstrap's stopping gaps do not. | open |
| R1-4 | P3 | standards | skills/af-intake/evals/tracker_read_stub.py:59 | – | The eval stub still imitates the old give-up after 4 attempts. | open |

Verdict: blocked
