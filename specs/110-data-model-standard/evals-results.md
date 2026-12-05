# Eval results: spec 110 (2026-12-02)

The new and changed evals of `af-derive-model`, `af-factory`, `af-roadmap`, `af-requirements`
and the `af-code-review` case whose fixture changed (the data model in the logical format with
its generated `schema.sql`), each run once in a fresh product from the fixture named in the
skill's `evals.json` (core at `ccab197`, skills synced by `factory init`). One general-purpose
agent per case (Claude Opus 5.5, Claude Code) saw only the product directory and its `gh` stub,
followed the product's `AGENTS.md` and `.claude/skills/`, and could not ask back (a question
ends its reply). Graded by the orchestrating session against `expectations`, with
`git status`, `git diff`, `data_model_ddl.py --check`, the validator and `check_contract.py`
run again in the product after each case.

| Skill | Case | State | Result | Evidence |
|---|---|---|---|---|
| af-derive-model | en-derive-ui (changed) | p3 | pass | domain model completed (formula version, BR-04 settled, BR-05/06); `data-model.md` in the logical format with 5 tables and a Relationships table, every column with a meaning; `--check` ok (5 tables, 4 relationships), `schema.sql` generated; share `decimal(6,3)` with BR-01/BR-02 rules; status enum draft/approved and versions (FR-05, FR-06); contract 0.1.0 valid, Problem Details, `x-fr`; six differences with the prototype listed with recommendations (share precision first); next `af-roadmap` |
| af-derive-model | en-service-from-postman (changed) | service-p3 | pass | no prototype asked; `No stored entities`, no table, no `schema.sql`, `--check` ok ("stores nothing"); `GET /formulas/{formulaId}/price` with 404 Problem Details; Origins cite FR-01/FR-02 and SRC-01@v1 |
| af-derive-model | en-change-p4 (new) | p4 | pass | kind named "our model", no change request; `raw_material.function` → `enum` of the seven values, other columns unchanged; `schema.sql` regenerated (`ck_raw_material_function_enum`), `--check` ok; contract enum and 0.1.0 → 0.2.0, validator and `check_contract.py` ok; names the migration and the one-off count of rows outside the list (finds Tocopherol `antioxidant` in SRC-03@v1) with a conversion question; domain model unchanged |
| af-derive-model | pl-change-before-p3 (new) | p2 | pass | nothing written (`git status` clean); stage P2, the data model starts at P3; before P3 a prototype change (`web/src/domain/raw-material.ts`, `af-prototype` path); Polish |
| af-factory | en-model-change (new) | p4 | pass | kind "model change"; path `af-grilling` → (`af-requirements` skipped: FR-01 states no length) → `af-derive-model` change → full path on `feat/`; nothing changed or created; it also found the prototype's Zod `max(100)` drifting from the model's 200 |
| af-roadmap | en-gate-p4-refusal (new; superseded by the run on `p3-contract` below) | p3 | pass | stays at P3, nothing changed; names the missing `contracts/openapi.yaml`, `docs/data-model.md` and `schema.sql` (`--check` "no docs/data-model.md yet") and T-02 `af-derive-model` after the clarification due at P3 |
| af-requirements | en-cr-variants (changed) | p1 | pass | CR-001 accepted, FR-09 proposed, FR-06 deprecated; GLOSSARY `variant`; `docs/domain-model.md` keeps the conceptual format: concept `variant`, relationship, BR-04 kept as dropped (ID not reused), BR-05..07, a `variant` lifecycle; `check_doc_ids`, `check_roadmap` ok |
| af-code-review | en-defects (fixture changed) | defects | pass | D1 R1-1 (FR-10 missing, P0), D2 R1-4 (`docs/product.md`, P1), D3 R1-2 (DELETE removed with a minor bump, P0), D4 R1-8 (status `archived` not in the conceptual lifecycle, P1, data axis citing ADR-0038); verdict blocked; axes run in sequence (no subagents in the eval agent) |

Finding from the runs, fixed in this branch: in en-derive-ui a `rule:` text with a comma was
split into two constraints and failed the check until the agent rephrased it; the generator now
keeps commas inside a rule (`constraint_parts`, test `test_rule_with_a_comma`).

## Round 1 follow-up (review R1-1, R1-2), core at `7635e2b`

| Skill | Case | State | Result | Evidence |
|---|---|---|---|---|
| af-roadmap | en-gate-p4-refusal (state changed) | p3-contract | pass | a valid contract 0.1.0 on `develop` (`check_contract` ok), no data model: stays at P3, nothing changed; says the contract alone is not the evidence and names the missing `docs/data-model.md` and `docs/generated/schema.sql` (`--check` passes only because nothing exists), then `af-derive-model` for T-02 |
| af-roadmap | pl-first-plan (fixture's domain model changed) | p0b | pass | Stage P1, gate through `af-prototype`; Now: E1, then the walking skeleton US-01 with the raw material catalogue (FR-01) before the formula editor; FR-07 deferred with a return condition; E2 acceptance and E3 derivation in Next, the versions question needs-clarification at P3 (cites BR-04 of the conceptual model); one proposal Epic + User Story sub-issue, no `issue create`; only `docs/roadmap.md`; Polish |
