# Review record: 403-gate3-invariant-refusal

## Round 1 – 2026-12-09 – `b3b42ee`

Axes: spec, standards

Reviewers: subagent, claude-opus-5-5

| ID | Severity | Axis | Location | Cites | Finding | Status |
|---|---|---|---|---|---|---|
| R1-1 | P2 | standards | stacks/fastapi/golden/api/app/items/rules.py:29 | stacks/fastapi/sections/tech.md (Invariant vectors) | The golden registry entry wraps a second model, `LargeShareNote`, not the type the endpoint uses (`ItemCreate`); the two declare the fields twice and drift (the note's bounds), so the vector cases never pass through the endpoint's type. | fixed in `91546f4` |
| R1-2 | P2 | spec | stacks/fastapi/managed/api/tests/contract/test_canon.py:52 | AC US1/1 | Nothing shows that every other check still runs on an accepted invariant refusal: the gate tests cover only the decision, and no golden mutation breaks an accepted refusal in another way (a body that breaks the schema). | fixed in `91546f4` |
| R1-3 | P2 | spec | docs/tech.md:536 | II | The "Invariant vectors" section lists the golden vectors CI runs but not the new `large-share-note.json`, which runs in both stacks. | fixed in `91546f4` |
| R1-4 | P3 | standards | stacks/fastapi/golden/api/app/items/rules.py | stacks/fastapi/sections/tech.md (Layers) | A new module kind, `app/items/rules.py`, outside the per-domain layout; put the rule in `schemas.py` or name the module kind. | fixed in `91546f4` |
| R1-5 | P3 | standards | stacks/fastapi/managed/api/tests/contract/test_canon.py:44 | – | `refuses_an_invariant` checks a literal 422 although `conftest` has `UNPROCESSABLE`. | fixed in `91546f4` |
| R1-6 | P3 | spec | skills/af-fastapi/evals/fixture/catalog/contracts/openapi.yaml:179 | plan.md (Design) | The `af-fastapi` eval fixtures change (five canons, the discount fixture's domain model), but neither the plan nor the tasks name them. | fixed in `91546f4` |
| R1-7 | P3 | spec | skills/af-fastapi/evals/fixture/gate-failure/api/app/items/schemas.py:24 | plan.md (Design) | The `gate-failure` fixture replaces the golden `schemas.py` without BR-03's model validator, so it differs from the golden slice in more than its injected defect. | fixed in `91546f4` |

Verdict: pass with remarks

## Round 2 – 2026-12-09 – `91546f4`

Axes: spec, standards

Reviewers: subagent, claude-opus-5-5

No findings.

Verdict: pass
