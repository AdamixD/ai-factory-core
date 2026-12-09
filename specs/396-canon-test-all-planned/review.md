# Review record: 396-canon-test-all-planned

## Round 1 – 2026-12-09 – `94e254e`

Axes: spec, standards

Reviewers: subagent, claude-opus-5-5

| ID | Severity | Axis | Location | Cites | Finding | Status |
|---|---|---|---|---|---|---|
| R1-1 | P1 | standards | generator/tests/test_fastapi_workflow.py:79 | FR-001 | No test fails when the `API test` step drops `not contract`: the assertions use the canon test's markers `{contract, db}` only, which `not db` already leaves out. Also assert that no step selects a test marked `contract` alone. | fixed in `ae33d9b` |
| R1-2 | P3 | standards | generator/tests/test_fastapi_workflow.py:31 | – | The comment on `selected` claims the `eval` gets only names, `and`, `or`, `not` and parentheses, but nothing enforces it; check the expression against an allow-list first. | fixed in `ae33d9b` |
| R1-3 | P3 | standards | generator/tests/test_fastapi_workflow.py:56 | – | `pytest_steps` splits each `run:` line alone, so a command continued with `\` is read wrong or raises `ValueError`; join continued lines first. | fixed in `ae33d9b` |

Verdict: blocked

## Round 2 – 2026-12-09 – `ae33d9b`

Axes: spec, standards

Reviewers: subagent, claude-opus-5-5

No findings.

Verdict: pass
