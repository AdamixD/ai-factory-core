# Review record: 525-step-starts

## Round 1 – 2026-12-10 – `c2d00f1a`

Axes: spec, standards, ui

Reviewers: subagent, claude-opus-5-5

| ID | Severity | Axis | Location | Cites | Finding | Status |
|---|---|---|---|---|---|---|
| R1-1 | P1 | spec | skills/af-pr/SKILL.md:145 | II, FR-014, FR-64 | Step 6 still says that on exit 2 the agent writes `Usage: unknown (not recorded: …)` and goes on because the record never holds the pull request back; on the full path the gate now fails without a valid `usage.json`, so the skill sends the agent to a pull request sure to fail, without the remedy. | open |
| R1-2 | P1 | spec | skills/af-pr/SKILL.md:148 | FR-006, FR-64 | Step 6 stops on every `was not invoked` line of `write`, but `write` never reads `review.md`: after the maintainer's override is committed, a later `af-pr` run stops again on the overridden step with a false "CI Review record fails until then". | open |
| R1-3 | P1 | spec | docs/tech.md:1687 | II, FR-012, FR-014 | The execution card's description still names the source label "commits (end of step, approximate)" and omits "feature hook, approximate", "review record, approximate" and the seventh `review` row. | open |
| R1-4 | P1 | ui | dashboard/e2e/__screenshots__/work.spec.ts/failing-pull-requests-dark.png | FR-24, ADR-0037 | The baseline changed although nothing in the range touches Work in progress: the main inset moved about 2 px (x≈280 instead of 278) while the light twin and the merge base keep 278; probably an unsettled layout under emulation. | open |
| R1-5 | P2 | standards | scripts/execution_record.py:314 | – | `step_notes` repeats the logic and wording of `step_gate` in `check_review_record.py`; the writer's and CI's messages can drift; the text belongs in `record_rules.py`. | open |
| R1-6 | P2 | ui | dashboard/src/test/dashboard.fixture.json:243 | FR-012, AC US3/5 | No unit test or end-to-end state renders "feature hook, approximate" (no `hook` step anywhere), and no screen state shows the six-step card of a version 1 record any more. | open |
| R1-7 | P3 | standards | scripts/execution_record.py:40 | – | The writer imports the whole CI check `check_review_record` only for its `ROUND` regex. | open |
| R1-8 | P3 | standards | scripts/tests/test_check_review_record.py:60 | – | `test_missing_and_invalid_record_fail` tests only a missing record, and the gate's "not JSON" branch has no test. | open |
| R1-9 | P3 | standards | scripts/factory_status.py:34 | – | The docstring lists the `scripts/ci/` modules a product needs beside this script; `record_rules.py`, now imported by `check_review_record.py`, is missing. | open |
| R1-10 | P3 | spec | scripts/execution_record.py:314 | contracts/execution-record-v2.md, contracts/step-gate.md | The messages differ from the contracts: `(timed from commits)` vs `(<source or "not timed">)`, the writer's extra "; CI Review record fails until then", and "the records of <tools> show" vs "<tools> show". | open |

Verdict: blocked
