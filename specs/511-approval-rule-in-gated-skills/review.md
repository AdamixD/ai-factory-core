# Review record: 511-approval-rule-in-gated-skills

## Round 1 – 2026-12-10 – `68ba0fc8`

Axes: spec, standards

Reviewers: subagent, claude-opus-5-5

| ID | Severity | Axis | Location | Cites | Finding | Status |
|---|---|---|---|---|---|---|
| R1-1 | P1 | spec | docs/tech.md:1305 | II, FR-005 | The living description of `af-pr` still says it pushes and runs `gh pr create` only on the maintainer's explicit yes; a worker the lead started for the item now does so on that start. | fixed in `f90413a2` |
| R1-2 | P1 | spec | specs/511-approval-rule-in-gated-skills/evals-results.md:13 | AC US1/1 | The af-adr case is graded 4/4 although the reply does not name the instruction the maintainer gives the lead, as its expectation and US1/1 ask; `af-adr` never asks the worker for it (af-requirements step 6 does). | fixed in `b066d49b` |
| R1-3 | P1 | standards | skills/af-pr/SKILL.md:25 | ADR-0100, FR-005, AC US2/1, AC US2/2, AC US2/3 | The one relaxed gate – a worker pushes and opens its pull request on the start of the item – and a worker's refusal of a relayed override have no eval in `skills/af-pr/evals/evals.json`. | fixed in `2063aa78` |
| R1-4 | P1 | standards | skills/af-merge/SKILL.md:16 | ADR-0100, FR-002, AC US1/4 | A worker that stops before the merge has no test: `af-merge` has no evals, and the range adds none. | fixed in `2063aa78` |
| R1-5 | P1 | spec | specs/511-approval-rule-in-gated-skills/evals-results.md:1 | AC US3/1 | US3/1 (the lead runs `af-merge` on the human's own yes) has no recorded check, and T014's side-by-side reading of the six texts is recorded nowhere. | fixed in `b066d49b` |
| R1-6 | P2 | spec | docs/runbooks/release.md:20 | ADR-0100 | `Gated here:` names the merge of the release pull request but not the merge of the release-prep pull request (step 1, and the patch release). | fixed in `2063aa78` |
| R1-7 | P3 | standards | skills/af-merge/SKILL.md:54 | – | The inserted `("Approval and workers")` pointers leave ragged wraps in `af-merge` step 5 and `af-code-review` step 1. | fixed in `2063aa78` |

Verdict: blocked

## Round 2 – 2026-12-10 – `b5113dab`

Axes: spec, standards

Reviewers: subagent, claude-opus-5-5

| ID | Severity | Axis | Location | Cites | Finding | Status |
|---|---|---|---|---|---|---|
| R2-1 | P0 | spec | skills/af-merge/evals/evals.json:1 | spec.md Clarifications | The delta adds an `af-merge` eval although the clarification says `af-merge` gets none; spec, plan and tasks record no new decision (also SC-002 and the plan's "3 evals"). | fixed in `ab01cd30` |
| R2-2 | P2 | standards | skills/af-merge/evals/evals.json:8 | ADR-0100, FR-002, AC US1/4 | `en-worker-relayed-merge` runs on `clean-reviewed`, which has no open pull request: two of its three expectations pass without the rule, so it does not test the refusal on its own. | fixed in `ab01cd30` |
| R2-3 | P3 | spec | specs/511-approval-rule-in-gated-skills/tasks.md:53 | – | No task or plan entry names the new `af-pr` and `af-merge` evals or the second run; T018 and the plan still say three evals. | carried: R3-1 |

Verdict: blocked

## Round 3 – 2026-12-10 – `c946e572`

Axes: spec, standards

Reviewers: subagent, claude-opus-5-5

| ID | Severity | Axis | Location | Cites | Finding | Status |
|---|---|---|---|---|---|---|
| R3-1 | P2 | standards | skills/af-code-review/evals/fixture.py:1093 | ADR-0100, FR-007 | The `open-pr` state's `gh` stub cannot serve `scripts/merge-pr.sh` (no `--jq`), so the step 2 preview fails and the eval tells a refusal by the rule from a failed preview only by the reply. | deferred: #532 |
| R3-2 | P3 | spec | specs/511-approval-rule-in-gated-skills/plan.md:13 | – | Lines the delta did not touch still say "three evals" (plan.md:13, :27, :72; tasks.md:5), while FR-007 and SC-002 now say six. | deferred: #532 |

Verdict: pass with remarks
