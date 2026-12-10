# Review record: 440-contract-rules-data-model

## Round 1 – 2026-12-10 – `f52f9447`

Axes: spec, standards

Reviewers: subagent, claude-opus-5-5

| ID | Severity | Axis | Location | Cites | Finding | Status |
|---|---|---|---|---|---|---|
| R1-1 | P1 | spec | specs/440-contract-rules-data-model/plan.md:59 | AC US1/1–4, AC US4/1–2, AC US5/1–4 | T012 is done, but every row of plan.md "Validation" still reads `to record`: User Stories 1, 4 and 5 (checked by reading), the new `af-derive-model` evals, the template smoke and the golden run (SC-001, SC-004) have no recorded result. | open |
| R1-2 | P2 | standards | stacks/common/managed/data-model.schema.json:10 | ADR-0068, ADR-0093 | `data_class` changes from a string to an array, but `model.json`'s `format` stays 1 (schema `const`, `scripts/data_model.py`, `docs/tech.md`), so a reader that checks `format` cannot tell the two shapes apart; raise it to 2, or say in its description why a changed type keeps 1. | open |
| R1-3 | P2 | spec | stacks/fastapi/managed/api/scripts/schema_compare.py:258 | AC US2/4 | No test covers that comments are compared only once the structure matches; the golden mutation of a drifted column would still pass if comment differences were printed beside it. | open |
| R1-4 | P3 | standards | scripts/data_model.py:102 | – | `CLASSES` is now used only to slice `DATA_CLASSES = CLASSES[1:]`; define `DATA_CLASSES` directly. | open |

Verdict: blocked
