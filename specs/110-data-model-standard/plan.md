# Implementation Plan: Data model standard – conceptual and logical formats, generated DDL and the change mode

**Branch**: `feat/110-data-model-standard` | **Date**: 2026-12-02 | **Spec**: [spec.md](spec.md)

## Summary

ADR-0038 and the F1.17 part of ADR-0039 in skills, one managed script, CI and documents: the
generator and its tests first (the formats' examples and the fixtures are checked by it), then
the two formats, the skills that write and read them, the router, review and roadmap, the
fixtures and evals, CI, and the change request. Standard library Python; one new core CI job
with a PostgreSQL 16 service container.

## Technical Context

- Python 3.10+ standard library: `scripts/data_model_ddl.py` is a managed file run with plain
  `python3` in products, like the checks in `scripts/ci/`.
- PostgreSQL 16 key words: Appendix C of the PostgreSQL 16 documentation, every word that is
  reserved in PostgreSQL (plain, "can be function or type", "requires AS"); identifiers up to
  63 bytes (section 4.1.1).
- `uv run generator/factory_sync.py` regenerates the `.claude/` copies of `af-grilling` and
  `af-code-review` (the product skills have no copy in core).
- Evals run in fresh fixture products (subagents), graded by the expectations, the generator's
  `--check` and `check_contract.py`.

## Constitution Check

| Principle | Result |
|---|---|
| I. Spec Kit path | Pass – full path, this directory |
| II. `docs/` is the living state | Pass – `docs/tech.md`, `docs/structure.md`, GLOSSARY and the register change in this pull request |
| III. Stable identifiers | Pass – FR-16 replaced by a new row through a change request, kept until the maintainer accepts it |
| VI. Guardrails are checks | Pass – the logical format is enforced by CI `Data model`; the conceptual rules by review axis `data` (ADR-0038) |
| VII. Decisions | Pass – ADR-0038 and ADR-0039 accepted; feature details in Clarifications |
| VIII. English | Pass; Polish only in eval prompts and fixture data |

## Design

1. **Generator** `scripts/data_model_ddl.py` (from the maintainer's verified draft, hardened):
   - Parse `## <table>` sections (skipping `## Relationships` and `## Computed values`), the
     title line, the `Concept:` line and the column table; the Relationships table.
   - Errors: names not lower snake case or reserved or longer than 63 bytes; logical name not
     the table name in Title Case (`ID`, `URL`, `VAT`); missing title or `Concept:` line; wrong
     header or cell count; Null, Class, Meaning, Origin rules; unknown type, key or
     constraint; a constraint on the wrong type; `decimal(p,s)` with `s > p` or `p = 0`; enum
     values empty or repeated; `UK(...)` naming unknown columns or missing on a member; no PK;
     a foreign key to a missing or non-key column, not named `<parent>_id` or
     `<role>_<parent>_id`, without its relationship row, or whose nullability disagrees with
     the cardinality or `set null`; a relationship row without its key or with an empty
     phrase; a model with tables but no Mermaid `erDiagram`; a generated name over 63 bytes.
   - Output: PostgreSQL 16 DDL, type mapping and `COMMENT ON` of ADR-0038; constraint names
     `pk_`, `uk_`, `ck_`, `fk_`.
   - Modes: write (default) and `--check`. No `docs/data-model.md`: pass, unless `schema.sql`
     exists (orphan). No tables (`No stored entities`): pass; `schema.sql` must not exist.
   - Tests `scripts/tests/test_data_model_ddl.py`: the format's example (read from the
     reference file) generates without errors and with the expected statements; one case per
     error; `--check` on outdated, orphan, missing and nothing-stored states.
2. **Formats.**
   - `skills/af-grilling/references/domain-model-format.md` (new): levels table, the
     conceptual rules (sections, Concepts, Relationships, Business rules, Lifecycles, Origin,
     naming), the rental-desk example. `product-level.md` points to it and says what P0b
     collects (concepts, relationships with phrases and cardinalities, systems of record,
     business rules) and that a gap is a question.
   - `skills/af-derive-model/references/data-model-format.md` (replaced): the logical rules,
     naming and constraint names, the rental-desk example, computed values (late-fee-service
     for nothing stored), generated DDL and modelling tools (erwin: Reverse Engineer from the
     script; the repository stays the source of truth).
3. **Skills.**
   - `af-derive-model`: modes derive (P3) and change (P3–P5); derive completes the conceptual
     model, writes the logical model, runs the generator; change names the kind of type change
     (ADR-0039 table), changes the logical model (and the conceptual one when a concept,
     relationship or rule changes), regenerates, updates the contract and its version by the
     contract rules (from `1.0.0` the backend stack's rule), names the migration and the data
     check for the plan from P4; refuses before P3 naming `af-prototype`.
   - `af-factory` `references/paths.md`: kind "model change".
   - `af-code-review` `references/axis-data.md`: point 4 Class, point 5 by ADR-0039, a point
     for the conceptual rules, `schema.sql` edited by hand.
   - `af-roadmap` (SKILL.md step 2, `roadmap-format.md` P0b and P3 rows): P3 → P4 needs the
     logical model, a passing `Data model` and a valid contract.
   - `af-requirements` step 5: the conceptual model in its format; Impact names
     `docs/generated/schema.sql`, and a type change routes to "model change".
4. **Fixtures and evals.**
   - `af-roadmap` fixture: domain models in the conceptual format; new state `p4` (p3 + the
     logical model, `schema.sql`, contract 0.1.0, roadmap at P4) with a shared
     `formula_data_model()`.
   - `af-code-review` fixture: its data model from `formula_data_model()` and the generated
     `schema.sql` on `develop` and on the archive branch.
   - `af-factory` fixture: state `p4`.
   - Evals: `af-derive-model` `en-derive-ui` (new format, `schema.sql`), new `en-change-p4`,
     `pl-change-before-p3`; `af-factory` new `en-model-change`; `af-roadmap` new
     `en-gate-p4-refusal`; `af-requirements` `en-*` expectation on the conceptual format.
5. **CI and distribution.**
   - `stacks/common/stack.yaml`: managed `scripts/data_model_ddl.py`; class `data` gains
     `docs/generated/schema.sql`.
   - `stacks/common/managed/ci.yml`: job `Data model`.
   - Core `ci.yml`: job `Data model` (unit tests run in `Sources`; this job generates the
     example's DDL and applies it to `postgres:16` pinned by digest, then asserts tables,
     comments, foreign keys and the enum check); Init smoke runs the managed script and checks
     the job and the class.
6. **Documents.** `docs/tech.md` (checks, file classes), `docs/structure.md`, the template's
   `docs/structure.md` and `docs/tech.md`, GLOSSARY (conceptual model, logical model, data
   class, system of record, business rule), change request CR-003 and FR-28 replacing FR-16
   (`af-requirements`).

## Risks

- The PostgreSQL job depends on a container image: pinned by digest.
- Evals cost agent runs: the new and changed cases are run once and recorded in
  `evals-results.md`.
