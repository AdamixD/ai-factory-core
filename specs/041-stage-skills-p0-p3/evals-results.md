# Eval results – stage skills P0–P3 (2026-11-30)

Each case ran once in a fresh product made by
`skills/af-roadmap/evals/fixture/fixture.py` (core at this branch, skills synced
after the standards review), by a sub-agent that saw only the product directory,
picked the skill from the descriptions itself and could not get answers to its
questions. Graded against `skills/<name>/evals/evals.json`; files and checks were
inspected after each run.

| Skill | Case | State | Result | Evidence |
|---|---|---|---|---|
| af-roadmap | pl-first-plan | p0b | pass | Stage P1; walking skeleton first, catalogue before the editor; FR-07, FR-08 `deferred` with return conditions; versions question `decide-at: P3`; issue proposed, not created; Polish; `[ok] Roadmap` |
| af-roadmap | en-change-request | p1-cr | pass | check red before, `[ok] Roadmap` after; FR-06 → FR-09 in E3 and E4; IDs kept; Stage P1 |
| af-roadmap | pl-gate-refusal | p0b-open | pass | no roadmap; all rows `proposed`, glossary and domain model missing; names `af-grilling` and `af-requirements`; Polish |
| af-roadmap | en-service-stages | service-p0b | pass | Stages P0a, P0b, P3, P4, P5, Current P3; P3 item from SRC-01 via `af-derive-model`; FR-03 `deferred`; `[ok] Roadmap` |
| af-roadmap | en-gate-p3-refusal | p2 | pass | Stage stays P2; names the missing `prototype-v1.md` and `af-prototype`; no file changed |
| af-prototype | en-build-story | p1 | pass | domain, mock (SRC-03 rows), shared client, feature, unit tests, `e2e/raw-materials.spec.ts` ending with axe; verified: lint, typecheck, 32 unit tests, 2 e2e pass; walkthrough line given |
| af-prototype | pl-acceptance | p2-new-source | pass | record in the format; SHA = `origin/develop`; SRC-02@v2 (current) listed and the v1 citations of FR-03/FR-05 flagged; precision as a decision (FR-03 already requires it), water-phase-first as a CR from SRC-02@v2 §4; annotated tag on the SHA, origin has no tag; `[ok] Sources`; Polish |
| af-prototype | en-gate-refusal | p1 | pass | no file, no tag; names US-02..US-04 not done; offers a partial review |
| af-derive-model | en-derive-ui | p3 | pass | `erDiagram`, four tables, every Origin filled except `id`; status `enum(draft, approved)`, linear versions; OpenAPI 3.1.0, 0.1.0, 7 `x-fr`, Problem Details, no remote `$ref`; validator OK, `[ok] Contract`; prototype comparison reported as impossible (no schemas at the accepted commit) instead of invented |
| af-derive-model | pl-zod-mismatch | p3 + Zod | pass | lists `multipleOf(0.01)` vs three decimals, `min(0)`, `max(100)` length, empty `function` with recommendations and asks; validator OK; Polish |
| af-derive-model | en-service-from-postman | service-p3 | pass | no prototype asked; `GET /formulas/{id}/price` with `Price` and a 404 Problem Details; cites SRC-01@v1, FR-01, FR-02; validator OK, `[ok] Contract` |
| af-derive-model | pl-gate-refusal | p2 | pass | nothing written; names the missing record and stage P2, then `af-prototype` and `af-roadmap`; Polish |

**12 of 12 pass** (SC-001: at least 80 % per skill).

## Findings (follow-ups, not failures)

- **Change requests have no register or ID format.** Agents asked where `CR-NNN`
  comes from (`af-requirements` names change requests but defines no ID). Follow-up
  for `af-requirements` (F1.4).
- **Domain model after a change request.** `docs/domain-model.md` is written by
  product grilling; after a CR nobody is told to update it. Follow-up for
  `af-grilling` / `af-requirements`.
- **Services without storage.** `data-model-format.md` assumes tables; a stateless
  service (pricing) produced a model of returned values instead. Add the case to
  the format (F1.11 or F2.1).
- **Issue creation after a yes** was not exercised (no GitHub remote in the
  fixture); only the proposal was. A `gh` stub in the fixture is a follow-up.
- **Fixture limitation:** states p2 and p3 mark stories `done` without prototype
  code; two agents flagged it correctly. Good enough for gate and record cases;
  a fixture with built stories would test the Zod comparison end to end.
