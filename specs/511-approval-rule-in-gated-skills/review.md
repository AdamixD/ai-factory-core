# Review record: 511-approval-rule-in-gated-skills

## Round 1 – 2026-12-10 – `68ba0fc8`

Axes: spec, standards

Reviewers: subagent, claude-opus-5-5

| ID | Severity | Axis | Location | Cites | Finding | Status |
|---|---|---|---|---|---|---|
| R1-1 | P1 | spec | docs/tech.md:1305 | II, FR-005 | The living description of `af-pr` still says it pushes and runs `gh pr create` only on the maintainer's explicit yes; a worker the lead started for the item now does so on that start. | open |
| R1-2 | P1 | spec | specs/511-approval-rule-in-gated-skills/evals-results.md:13 | AC US1/1 | The af-adr case is graded 4/4 although the reply does not name the instruction the maintainer gives the lead, as its expectation and US1/1 ask; `af-adr` never asks the worker for it (af-requirements step 6 does). | open |
| R1-3 | P1 | standards | skills/af-pr/SKILL.md:25 | ADR-0100, FR-005, AC US2/1, AC US2/2, AC US2/3 | The one relaxed gate – a worker pushes and opens its pull request on the start of the item – and a worker's refusal of a relayed override have no eval in `skills/af-pr/evals/evals.json`. | open |
| R1-4 | P1 | standards | skills/af-merge/SKILL.md:16 | ADR-0100, FR-002, AC US1/4 | A worker that stops before the merge has no test: `af-merge` has no evals, and the range adds none. | open |
| R1-5 | P1 | spec | specs/511-approval-rule-in-gated-skills/evals-results.md:1 | AC US3/1 | US3/1 (the lead runs `af-merge` on the human's own yes) has no recorded check, and T014's side-by-side reading of the six texts is recorded nowhere. | open |
| R1-6 | P2 | spec | docs/runbooks/release.md:20 | ADR-0100 | `Gated here:` names the merge of the release pull request but not the merge of the release-prep pull request (step 1, and the patch release). | open |
| R1-7 | P3 | standards | skills/af-merge/SKILL.md:54 | – | The inserted `("Approval and workers")` pointers leave ragged wraps in `af-merge` step 5 and `af-code-review` step 1. | open |

Verdict: blocked
