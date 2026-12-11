# Review record: 582-agents-window-worker

## Round 1 – 2026-12-11 – `3765d199`

Axes: spec, standards

Reviewers: subagent, claude-opus-5-5

| ID | Severity | Axis | Location | Cites | Finding | Status |
|---|---|---|---|---|---|---|
| R1-1 | P3 | spec | docs/runbooks/copilot-harness-test.md:156 | spec FR-002 | The "Reading" bullet says the generated `af-worker` "is offered and runs in the Agents window", but the evidence shows `af-worker` listed and `p582-full` (af-worker's tools) run as a subagent. | fixed in `42e41673` |

Verdict: pass with remarks

## Round 2 – 2026-12-11 – `42e41673`

Axes: spec, standards

Reviewers: subagent, claude-opus-5-5

| ID | Severity | Axis | Location | Cites | Finding | Status |
|---|---|---|---|---|---|---|
| R2-1 | P1 | spec | docs/runbooks/copilot-harness-test.md:157 | FR-002, SC-001 | The corrected "Reading" bullet matches the evidence (`af-worker` offered, `p582-full` with its tools run), but spec FR-002 and SC-001 still say `af-worker` runs in the Agents window; the runbook and the spec disagree. | fixed in `d071879b` |

Verdict: blocked

## Round 3 – 2026-12-11 – `d071879b`

Axes: spec, standards

Reviewers: subagent, claude-opus-5-5

No findings.

Verdict: pass
