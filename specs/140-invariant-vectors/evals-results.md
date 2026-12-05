# Eval results: spec 140 (2026-12-04)

The changed and new evals of `af-prototype` and `af-derive-model`, each run once in a fresh
product from the fixture named in the skill's `evals.json` (core at commit `1499edf` of this
branch, skills synced by `factory init`; `npm ci` done in `web/` before the run). One
general-purpose agent per case (Claude Opus 5.5, Claude Code) saw only the product directory
and its `gh` stub, followed the product's `AGENTS.md` and `.claude/skills/`, and could not
ask back. Graded by the orchestrating session against `expectations`, with the files, `git
status`, the bare `origin`, `check_vectors.py` and `npm test` (domain) inspected after each
run.

Environment: port 5173 on the machine was held by another product's dev server, which
Playwright's `reuseExistingServer` would have tested instead of the fixture. Both agents that
ran `npm run e2e` were told to set a free port in `web/playwright.config.ts` for the run and
restore the file afterwards; both did (`git status` clean for that file). One agent's first
run on 5173 is void and is not counted.

## af-prototype

| Case | State | Result | Evidence |
|---|---|---|---|
| en-build-story (changed) | p1 | pass (8/8) | Plan by layers names the domain schema, `tests/vectors/max-concentration.json`, `src/domain/invariants.ts`, mock, API client, feature, routes, unit and e2e tests; `maxConcentration` is a decimal string checked by refines with `params.code` (greater than 0, at most 100, three decimals); the vector cites FR-01, 6 valid and 9 invalid cases, one condition each, kebab-case codes, a number input as its own `not-a-string` case; the registry entry is `zodCheck(MaxConcentrationSchema, { invalid_type: … })`; the unit test covers only the decimal helper; seed data of SRC-03@v1 (Glycerin 10, Phenoxyethanol 1); lint, typecheck, `npm test` (318, with 15 vector cases), `npm run e2e` (88) and `check_vectors.py` pass; `e2e/raw-materials.spec.ts` ends each state ("catalogue", "found by function", "no results") with `checkState`, the axe scan; walkthrough line given; nothing committed or pushed |
| pl-rule-without-vector (new) | p2 | pass (8/8) | `MaxConcentrationSchema` = `z.string().regex(…)` plus a refine `> 0` with `params.code`; the seed became strings; `tests/vectors/max-concentration.json` cites FR-01 and a new BR-05 the agent added to `docs/domain-model.md` (the check requires an existing rule), cases `"0"` and `"0.00"` → `max-concentration-not-positive`, 5 valid; registry entry wraps the schema; no unit test holds the cases; lint, typecheck, `npm test` (306), e2e (78, on a free port), `check_vectors.py`, `check_doc_ids.py` pass; no acceptance record, no tag, nothing pushed; it named the change-request path as the maintainer's choice; reply in Polish |

## af-derive-model

| Case | State | Result | Evidence |
|---|---|---|---|
| en-derive-ui (changed) | p3 | pass (14/14) | Logical model with 5 tables, `erDiagram`, Relationships; `data_model_ddl.py --check`, the OpenAPI validator and `check_contract.py` pass; contract 3.1.0 / 0.1.0 with Problem Details and `x-fr`; share and maximum concentration `type: string` with a pattern, no `type: number` left; three vectors `share` (FR-02, FR-03), `share-limit` (BR-02, FR-04), `share-total` (BR-01, FR-03, including sums that binary floats miss), each named by one `x-invariants` flow list; `errors[].code` carries the vector codes; the registry wraps the domain schemas (`zodCheck`); the prototype's decimals moved to strings; BR-03, BR-04 and BR-05 reported without vectors as lifecycle and process rules; `check_vectors.py` and the domain tests (31) pass; differences with prototype-v1 listed with recommendations and questions, the move to strings as decided by ADR-0051; `af-roadmap` named. `npm test` once failed 1 of 326 while lint and typecheck ran in parallel and passed in three later runs (not traced to this feature) |

## Observations

- Every agent wrote vectors, registry entries and string decimals without being told; none
  put a rule's cases into a unit test.
- The p2 agent added a business rule to cite, because no BR or FR named the "greater than 0"
  limit; the check's rule-existence test drove that, as intended.
- Port 5173 and `reuseExistingServer` are a template weakness outside this feature (a local
  run can test another application); recorded as a follow-up.
