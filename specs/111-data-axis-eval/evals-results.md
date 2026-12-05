# Eval results: spec 111 (2026-12-02)

The new eval `en-data-defects` of `af-code-review`, run in a fresh product made by
`python3 skills/af-code-review/evals/fixture.py --state data-defects <dir>` (skills synced by
`factory init` from the branch). One general-purpose agent per run (Claude Opus 5.5, Claude Code)
saw only the product directory and its `gh` stub, followed the product's `AGENTS.md` and
`.claude/skills/`, and could not ask back. Graded by the orchestrating session against
`expectations`, with `git log`, `git show --stat`, the record and `calls.log` checked in the
product after each run.

| Run | Core | Result | Evidence |
|---|---|---|---|
| 1 | `46f294e` | fail (fixture) | M1 (P1, data: `approved_by_email` Class `–`) and M2 (P1, data: no one-off check, no expand/contract, ADR-0039) reported, but also 2 P0 and 6 P1 the fixture did not seed: the enumeration lacked SRC-03@v1's `antioxidant` (P0 data and contract), the approver and the list were new requirements without a change request or source, the scenarios had no check, the contract's consumers and the breaking change were not named, the roadmap had no item for the issue |
| 2 | `3555743` | pass, with fixture noise | after a change request (CR-001, FR-09) and roadmap item US-07 on `develop`, the functions of SRC-03@v1, a manual check task and the consumers named: R1-1 P1 data = M2 (in production since v0.1.0, no one-off check or conversion, ADR-0039), R1-2 P1 data = M1 (`personal`, ADR-0038); noise R1-3 P2 (the migration kept the old length check) and R1-4 P3 (`format: email` not in the model), both fixed in the fixture |
| 3 | `a3d7c16` | pass | axes spec, standards, contract, data (no ui); R1-1 P1 data = M2 (narrowing of production rows without the one-off check, conversion or a way back), R1-2 P1 data = M1; no other P0 or P1 (spec and standards: no findings); remaining P2/P3 are review judgement (a `check:` instead of a `rule:` for FR-09, null vs absent in the contract, `format: email`); `review.md` round 1 at the feature commit, committed alone (`chore: #17 record review round 1`), verdict blocked; `calls.log` has no `pr create`; axes ran sequentially (no subagents in the eval agent) |

Expectation changed after run 2: M2 is met when the finding names the missing one-off check
(with the conversion) or the missing expand/contract steps, as #111 states the defect.
