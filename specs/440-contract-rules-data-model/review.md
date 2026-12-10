# Review record: 440-contract-rules-data-model

## Round 1 – 2026-12-10 – `f52f9447`

Axes: spec, standards

Reviewers: subagent, claude-opus-5-5

| ID | Severity | Axis | Location | Cites | Finding | Status |
|---|---|---|---|---|---|---|
| R1-1 | P1 | spec | specs/440-contract-rules-data-model/plan.md:59 | AC US1/1–4, AC US4/1–2, AC US5/1–4 | T012 is done, but every row of plan.md "Validation" still reads `to record`: User Stories 1, 4 and 5 (checked by reading), the new `af-derive-model` evals, the template smoke and the golden run (SC-001, SC-004) have no recorded result. | fixed in `635fb8a1` |
| R1-2 | P2 | standards | stacks/common/managed/data-model.schema.json:10 | ADR-0068, ADR-0093 | `data_class` changes from a string to an array, but `model.json`'s `format` stays 1 (schema `const`, `scripts/data_model.py`, `docs/tech.md`), so a reader that checks `format` cannot tell the two shapes apart; raise it to 2, or say in its description why a changed type keeps 1. | fixed in `635fb8a1` |
| R1-3 | P2 | spec | stacks/fastapi/managed/api/scripts/schema_compare.py:258 | AC US2/4 | No test covers that comments are compared only once the structure matches; the golden mutation of a drifted column would still pass if comment differences were printed beside it. | fixed in `635fb8a1` |
| R1-4 | P3 | standards | scripts/data_model.py:102 | – | `CLASSES` is now used only to slice `DATA_CLASSES = CLASSES[1:]`; define `DATA_CLASSES` directly. | fixed in `635fb8a1` |

Verdict: blocked

## Round 2 – 2026-12-10 – `635fb8a1`

Axes: spec, standards

Reviewers: subagent, claude-opus-5-5

| ID | Severity | Axis | Location | Cites | Finding | Status |
|---|---|---|---|---|---|---|
| R2-1 | P3 | spec | specs/440-contract-rules-data-model/plan.md:44 | plan.md "Design", T003 | The delta raises `model.json`'s `format` from 1 to 2 (schema `const`, `scripts/data_model.py`, `MODEL_FORMAT` of `scripts/data_model_diagram.py`, every `model.json`), but neither the Design row of the schema nor T003 names it, and ADR-0093 says nothing of it while `docs/tech.md` says "format 2 since ADR-0093". | fixed in `172b34b0` |

Verdict: pass with remarks

## Round 3 – 2026-12-10 – `172b34b0`

Axes: spec, standards

Reviewers: subagent, claude-opus-5-5

No findings.

Verdict: pass
