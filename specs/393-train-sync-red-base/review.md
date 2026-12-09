# Review record: 393-train-sync-red-base

## Round 1 – 2026-12-09 – `6158465`

Axes: spec, standards

Reviewers: subagent, claude-opus-5-5

| ID | Severity | Axis | Location | Cites | Finding | Status |
|---|---|---|---|---|---|---|
| R1-1 | P1 | spec | scripts/tests/test_merge_pr_sync_red_base.sh:121 | FR-002, FR-004 | No case reaches the refusal of step 4, where the helper runs again on the merged head and the exemption no longer holds: the head never moves, so deleting the re-check fails no test. | fixed in `06d0d70` |
| R1-2 | P1 | spec | docs/runbooks/merge-train.md:3 | II | The runbook says the train merges only when the base tip and the head are green; it now also takes an exempt sync pull request onto a red `develop`, and the runbook does not say so. | fixed in `06d0d70` |
| R1-3 | P2 | standards | scripts/tests/test_merge_pr_sync_red_base.sh:365 | – | The case "the sync's Core sync missing" asserts only the exit code, not the reason; an unrelated refusal would pass it. | fixed in `06d0d70` |
| R1-4 | P3 | spec | scripts/tests/test_merge_pr_sync_red_base.sh:137 | FR-003, FR-004 | A base pending past the timeout is not tested, only a base without checks. | fixed in `06d0d70` |
| R1-5 | P3 | standards | scripts/merge-pr.sh:17 | – | Step 4 of the header still says the train refuses only when the base has `core-sync.yml`; under the exemption it also refuses without it. | fixed in `06d0d70` |
| R1-6 | P3 | standards | scripts/merge-pr.sh:157 | – | `sync_exemption_of` repeats `rm -rf "$dir"` on three exit paths. | fixed in `06d0d70` |

Verdict: blocked

## Round 2 – 2026-12-09 – `06d0d70`

Axes: spec, standards

Reviewers: subagent, claude-opus-5-5

No findings.

Verdict: pass

## Round 3 – 2026-12-09 – `fc62226`

Axes: spec, standards

Reviewers: subagent, claude-opus-5-5

No findings.

Verdict: pass
