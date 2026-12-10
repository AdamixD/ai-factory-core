# Review record: 486-gate3-state-preconditions

## Round 1 – 2026-12-10 – `885088e`

Axes: spec, standards

Reviewers: subagent, claude-opus-5-5

| ID | Severity | Axis | Location | Cites | Finding | Status |
|---|---|---|---|---|---|---|
| R1-1 | P2 | spec | stacks/fastapi/managed/api/tests/test_gates.py:364 | AC US2/1, FR-001 | The failure must name the declarations, the code received and the codes expected, but no test asserts the received part (`409 with code "…"` / `409 with no code`). | fixed in `81f1d9b` |
| R1-2 | P3 | standards | stacks/fastapi/managed/api/tests/contract/conftest.py:168 | – | `operation_preconditions` repeats `operation_invariants` line for line with another key; one helper would keep the two readings from drifting. | fixed in `81f1d9b` |
| R1-3 | P3 | standards | skills/af-fastapi/SKILL.md:468 | – | The gate-table row quotes `… declares x-invariants […] (and/or x-preconditions […]), so a 409 must carry …`, which does not match the message of an operation with only `x-preconditions`; a search for the printed message misses the row. | fixed in `81f1d9b` |
| R1-4 | P3 | spec | skills/af-code-review/references/axis-contract.md:36 | plan.md | The plan names only the breaking and version items of `axis-contract.md` and the "Invariants" row of the contract rules; the diff also adds item 6 "Preconditions" and a separate "Preconditions" row. | fixed in `81f1d9b` |

Verdict: pass with remarks

## Round 2 – 2026-12-10 – `81f1d9b`

Axes: spec, standards

Reviewers: subagent, claude-opus-5-5

No findings.

Verdict: pass
