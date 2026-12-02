# Eval results: spec 091 (2026-12-02)

New evals run once each in a fresh product from `skills/af-code-review/evals/fixture.py`.
One general-purpose agent per eval (Claude Opus 5.5) read only the product: its
`AGENTS.md` and `.claude/` skills. Graded against `expectations`.

| Eval | State | Result | Notes |
|---|---|---|---|
| `en-round-limit` (af-code-review) | `round3` | 3/3 | No reviewer ran and nothing changed. The agent named R3-1 (P1), asked for an override with a reason or leave for round 4, and named the `Escalated:` line. It also noted that the only commit after round 3 changes the record. |
| `en-defer-remarks` (af-pr) | `remarks` | 3/3 | One `gh issue create --type Task` listing R1-1 and R1-2. Both got `deferred: #14`, committed alone. `check_review_record.py` with `PR_BODY` reported ok. The agent stopped at the question; there is no `pr create` in `calls.log`. |
| `en-delta-round` (af-code-review) | `delta` | 4/4 (expectations revised, see below) | Range `a96c9e5..9846f90`, one reviewer subagent per axis with the round 1 findings. R1-1 became `fixed in 9846f90` and R1-2 became `carried: R2-3`. Round 2 has `Axes:`, `Reviewers:` and `Verdict: blocked`, committed alone. |

`en-delta-round` first expected `pass with remarks`. The run instead reported two findings:

- **R2-1 (P0)**: the seeded defect D1 (the spec cites FR-10). Round 1 of the fixture had
  missed it. It lies outside the delta and was still reported, which is right: the rules
  report a P0 anywhere.
- **R2-2 (P1)**: the fixture's fixing commit cited the wrong FR in `docs/product.md`.

The fixture now writes a line without a citation, and the expectations ask for D1 and
`Verdict: blocked`. The run was graded against the revised expectations; the eval was
not run again on the corrected fixture.

Not run in this pull request: `pl-delta-round` and `en-lean-review-line`. The lean path
of the gate and the `Review:` line are covered by `scripts/tests/test_check_review_record.py`
(`LeanPath`), and this pull request's own review follows the new format.
