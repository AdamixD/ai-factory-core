# Review record: 328-fastapi-contract-gates

## Round 1 – 2026-12-08 – `7b6fb12`

Axes: spec, standards

Reviewers: subagent, claude-opus-5-5

| ID | Severity | Axis | Location | Cites | Finding | Status |
|---|---|---|---|---|---|---|
| R1-1 | P1 | spec | stacks/fastapi/managed/api/scripts/gates.py:272 | SC-005, ADR-0050 | SC-005 says gate 1's post-processing stays within ADR-0050's revisit trigger (about 50 lines); it is now about 149 non-blank lines (`normalise` to `reachable`), and nothing reconciles that with SC-005 or ADR-0050's "new ADR" consequence. | fixed in `8b43817` |
| R1-2 | P1 | spec | skills/af-fastapi/evals/fixture/delete-item/contracts/openapi.yaml:110 | FR-008, ADR-0050 | The af-fastapi eval fixture canons (delete-item, categories, catalog, discount, unit-column) still declare `bearer`; with `auth.py` exporting `oauth2` roles, gate 1 fails on every operation and the evals cannot pass. | fixed in `8b43817` |
| R1-3 | P1 | spec | skills/af-fastapi/SKILL.md:205 | AC US2/5 | The single-member discriminated-union pattern is not tested or recorded anywhere. | fixed in `8b43817` |
| R1-4 | P1 | spec | skills/af-derive-model/evals/evals.json:10 | AC US2/4 | The af-derive-model evals do not expect core's `Problem`/`ProblemError`, named nested components, `oauth2` roles as scopes or `x-planned`. | fixed in `8b43817` |
| R1-5 | P3 | spec | stacks/fastapi/managed/api/scripts/gates.py:424 | plan decision 2 | `reachable` also drops unused security schemes; plan decision 2 names only schemas. | fixed in `8b43817` |
| R1-6 | P3 | standards | stacks/fastapi/managed/api/scripts/gates.py:212 | – | `reachable` returns early without `components.schemas`, so it skips the security-scheme pruning. | fixed in `8b43817` |
| R1-7 | P3 | standards | stacks/fastapi/managed/api/scripts/gates.py:195 | – | The local `exported` in `align_roles` shadows the module function `exported()`. | fixed in `8b43817` |
| R1-8 | P3 | standards | stacks/fastapi/managed/api/scripts/gates.py:1 | – | The module docstring does not mention that security schemes stay unresolved and unused ones are dropped. | fixed in `8b43817` |
| R1-9 | P3 | standards | stacks/fastapi/managed/api/tests/test_gates.py:248 | – | `test_a_role_that_differs_reaches_oasdiff_on_the_operation` only checks that the value reaches the fake oasdiff; its name overstates it. | fixed in `8b43817` |
| R1-10 | P3 | standards | stacks/fastapi/managed/api/tests/contract/conftest.py:43 | – | The re-raise of a `ModuleNotFoundError` from inside the product's `overrides.py` has no test. | fixed in `8b43817` |

Verdict: blocked

## Round 2 – 2026-12-08 – `8b43817`

Axes: spec, standards

Reviewers: subagent, claude-opus-5-5

| ID | Severity | Axis | Location | Cites | Finding | Status |
|---|---|---|---|---|---|---|

Verdict: pass
