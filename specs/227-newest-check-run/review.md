# Review record: 227-newest-check-run

## Round 1 – 2026-12-07 – `e50820d`

Axes: spec, standards

Reviewers: subagent, claude-opus-5-5

| ID | Severity | Axis | Location | Cites | Finding | Status |
|---|---|---|---|---|---|---|
| R1-1 | P2 | spec | docs/roadmap.md:50 | II | T-23 still plans "R8-1 cancelled-run match in `scripts/merge-pr.sh` (beside #227)"; the newest-run filter per app, workflow file, event and name closes R8-1, but the roadmap row was not updated. | carried: R2-1 |
| R1-2 | P3 | spec | .github/workflows/ci.yml:15 | – | The concurrency comment still describes the old rule (the train drops a superseded cancelled run). | fixed in `7215384` |
| R1-3 | P3 | spec | specs/227-newest-check-run/spec.md:19 | – | R8-1 is cited as "in spec 203"; the finding is in `specs/091-review-gate-and-comment/review.md`, spec 203 only lists it as out of scope. | fixed in `7215384` |

Verdict: pass with remarks

## Round 2 – 2026-12-07 – `7215384`

Axes: spec, standards

Reviewers: subagent, claude-opus-5-5

| ID | Severity | Axis | Location | Cites | Finding | Status |
|---|---|---|---|---|---|---|
| R2-1 | P2 | spec | docs/roadmap.md:50 | II | T-23 still plans "R8-1 cancelled-run match in `scripts/merge-pr.sh` (beside #227)"; the newest-run filter per app, workflow file, event and name closes R8-1, but the roadmap row was not updated. | deferred: #282 |

Verdict: pass with remarks
