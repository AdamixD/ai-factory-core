# Review record: 590-copilot-model-prices

## Round 1 – 2026-12-11 – `52637da5`

Axes: spec, standards

Reviewers: subagent, claude-opus-5-5

| ID | Severity | Axis | Location | Cites | Finding | Status |
|---|---|---|---|---|---|---|
| R1-1 | P1 | spec | scripts/tests/test_model_prices.py:88 | AC US1/2 | No test prices `gpt-6-luna` alone: nothing shows its cost is known at OpenAI's list rates and ranges between the short and the long cache-write rate without a split (the fixture's Luna slot has 800 unsplit cache-write tokens). | fixed in `497c6e90` |
| R1-2 | P1 | spec | scripts/tests/test_model_prices.py:88 | AC US1/3 | The test is tagged US1/1–3, but no assertion checks that the total of a record with both models equals the sum of the two models' costs; the pull request's total is not exercised. | fixed in `497c6e90` |
| R1-3 | P3 | standards | scripts/tests/test_model_prices.py:44 | – | Both test classes repeat `PRICES = factory_dashboard.read_prices()`; one module-level constant would do. | fixed in `497c6e90` |

Verdict: blocked

## Round 2 – 2026-12-11 – `497c6e90`

Axes: spec, standards

Reviewers: subagent, claude-opus-5-5

| ID | Severity | Axis | Location | Cites | Finding | Status |
|---|---|---|---|---|---|---|
| R2-1 | P3 | standards | scripts/tests/test_model_prices.py:45 | – | `Table` and `CopilotCost` each keep a class attribute `PRICES = PRICES` aliasing the module-level constant; the tests could use the module-level `PRICES` directly. | deferred: #660 |

Verdict: pass with remarks
