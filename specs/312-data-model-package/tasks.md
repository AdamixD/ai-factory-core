---
description: "Tasks of US-29 PR 1: data model convention, package, GR-DATA"
---

# Tasks: One erwin-compatible data model convention and the generated model package (US-29, PR 1)

**Input**: `specs/312-data-model-package/` (spec, plan, research, data-model, contracts, quickstart)

**Tests**: requested (ADR-0068 "Confirmation": one test per GR-DATA check, named with its ID;
header and byte-format tests against the reference export).

## Format: `[ID] [P?] [Story] Description`

## Phase 1: Setup

- [x] T001 Move today's `scripts/data_model_ddl.py` logic unchanged into `scripts/data_model_legacy.py` (functions `parse`, `generate`, constants; docstring: one-release legacy mode, ADR-0068 point 11) and keep its tests green against it (`scripts/tests/test_data_model_ddl.py` renamed to `scripts/tests/test_data_model_legacy.py`)
- [x] T002 [P] Copy the 11 header lines of the reference export into `scripts/tests/fixtures/data-model/export-headers.txt` (`<Part>: <header>`, nothing else from the kit)
- [x] T003 [P] Copy `specs/312-data-model-package/contracts/data-model.schema.json` to `stacks/common/managed/data-model.schema.json`

## Phase 2: Foundational (blocks every story)

- [x] T004 `scripts/data_model.py`: the domain catalogue constant (data-model.md §2, every `Domain` field) and the abbreviation constant (§3), `logical_name()`, rule physical names, suffix resolution (longest suffix)
- [x] T005 `scripts/data_model.py`: the configuration reader for the `data-model:` block with defaults and unknown-key errors (contracts/cli.md "Configuration"); product catalogue and abbreviation CSV readers (data-model.md §2, §3)
- [x] T006 `scripts/data_model.py`: the parser of the convention (data-model.md §1: Relationships with `Type` and multi-column FKs, kind line, 9-column table, `## Validation rules`, computed values with `Domain`), format errors citing the format reference, recognition of the previous format and of the legacy marker
- [x] T007 `scripts/data_model.py`: generated content (data-model.md §4: audit columns and relationships, positions, PK/AK/IF indexes, relationship ids, physical names, cardinality and null option words), `Model`, `build()`, `Model.to_json()` per `contracts/data-model.schema.json`
- [x] T008 [P] `scripts/tests/test_data_model.py`: parser, logical names, configuration defaults and errors, catalogue tables in the format reference equal the constants, `to_json()` validates against the schema's required keys

## Phase 3: User Story 2 – checked guardrails (P1)

**Goal**: every GR-DATA MUST is one check with one test. **Independent test**: each test feeds a minimal model breaking only its rule.

- [x] T009 [US2] `scripts/data_model.py`: `check_gr_data_001` … `check_gr_data_012` (the model-side part of 012 is the datatype comparison helper) and `check_gr_data_014` (WARN) per data-model.md §6, a registry, `Finding` formatting
- [x] T010 [P] [US2] `scripts/tests/test_data_model.py`: `test_gr_data_001_…` … `test_gr_data_011_…`, `test_gr_data_014_warns_…`, and a clean minimal model with no finding
- [x] T011 [US2] `policies/data-model/POLICY.md`: GR-DATA-001…018 (level, sentence, Incorrect/Correct example, rationale; scope `kind:product`, applies-to `[data, contract]`, version 0.1.0); run `uv run generator/factory_sync.py`

## Phase 4: User Story 1 – the package (P1)

**Goal**: the 11 CSV files and `model.json`, byte for byte. **Independent test**: the service-order fixture regenerates to its expected files.

- [x] T012 [US1] `scripts/data_model_ddl.py`: CLI per contracts/cli.md; DDL of the convention (FR-005: identity, uuid and now() defaults, `pk_`/`ak<n>_`/`if<n>_`/`fk_`/`ck_` names, checks for constraints and rules, comments); legacy dispatch with `WARN FR-42`
- [x] T013 [US1] `scripts/data_model_package.py`: CLI per contracts/cli.md; CSV writers per contracts/package-format.md; `model.json`; `--check` (missing/changed/extra `*.csv` and `model.json`, *.svg ignored) and the schema.sql datatype comparison (GR-DATA-012)
- [x] T014 [US1] `scripts/tests/fixtures/data-model/service-order/`: `data-model.md` (every kind, a subtype group, exposed tables, every domain, list and range rules; core's own names and definitions), `factory.yaml` with fictitious values, `expected/` (generated, then read line by line)
- [x] T015 [P] [US1] `scripts/tests/test_data_model_package.py`: headers equal `export-headers.txt`, byte format (no BOM, LF, no final newline, minimal quoting), row orders, determinism, golden comparison, a model name with `/` or `:` fails, `test_gr_data_012_…` (edited file, extra CSV, datatype mismatch with schema.sql)
- [x] T016 [P] [US1] `scripts/tests/test_data_model_package.py` (classes `Ddl`, `Modes`): new DDL cases (identity, defaults, AK/IF, rule checks, 63-byte names) and the legacy cases (marker → old output + warning; no marker → error; marker on the convention → error)
- [x] T017 [US1] `skills/af-derive-model/references/data-model-format.md`: the convention, the catalogue and abbreviation tables, the rental-desk example rewritten (master, transaction with a dependent table, event, `app_user`, exposed tables, rules), computed values with `Domain`, the package section, the legacy marker
- [x] T018 [US1] `.github/workflows/ci.yml` job `data-model`: the example → DDL and package; PostgreSQL 16 queries (tables incl. `app_user`, comments, identity, uuid default, AK and IF indexes, a rule check rejects a value, audit columns); step names citing GR-DATA IDs

## Phase 5: User Story 3 – no surrogate key in the API (P1)

- [x] T019 [US3] `scripts/ci/check_contract.py`: error 7 per contracts/cli.md "Contract check" (`model.json` `surrogate_key_columns`, snake and lower camel case, keys, parameter names, path variables)
- [x] T020 [P] [US3] `scripts/tests/test_check_contract.py`: `test_gr_data_013_…` (property, parameter, path variable in both cases fail; `…Uid` passes; no `model.json` skips; `workspace_keyword`-style partial names pass); `scripts/tests/test_data_model.py`: GR-DATA-010 cases

## Phase 6: User Story 4 – configuration and legacy mode (P2)

- [x] T021 [US4] `scripts/tests/test_data_model_package.py`: no `data-model:` block → neutral defaults in Model Details, Schemas, Tables, audit names; every key set → its value in its file; bad `created-on`; product catalogue that changes a core PostgreSQL type fails with GR-DATA-004; product abbreviation collisions fail
- [x] T022 [US4] `stacks/fastapi/golden/docs/data-model.md`: the legacy marker naming US-32's issue (#336); `golden.py run` / template smoke unchanged

## Phase 7: Integration

- [x] T023 `scripts/ci/sync_exemption.py` and `scripts/tests/test_sync_exemption.py`: `docs/generated/data-model/**` owned by sync; `docs/generated/schema.sql` not
- [x] T024 `generator/factory/data_model.py` (`regenerate(product, out)`), one call line in `generator/factory/product.py` `apply()`, `generator/tests/test_data_model_sync.py`
- [x] T025 `stacks/common/stack.yaml`: file class `data` += `docs/generated/data-model/**`; `managed:` append `scripts/data_model.py`, `scripts/data_model_legacy.py`, `scripts/data_model_package.py`, `stacks/common/managed/data-model.schema.json` → `.factory/schemas/data-model.schema.json`
- [x] T026 `stacks/common/managed/ci.yml`: job `data-model` runs both `--check` steps named with GR-DATA-001…012; the `Contract` step name adds GR-DATA-013; init smoke lines in `.github/workflows/ci.yml` for the new files and file class
- [x] T027 `uv run generator/factory_sync.py`, `check_must_coverage.py --list` (GR-DATA-001…013 covered in `common`), `python3 scripts/ci/check_doc_ids.py`

## Phase 8: Docs, skills, polish

- [x] T028 [P] `skills/af-derive-model/SKILL.md` (steps, handoff checklist, GR-DATA citations, the package) and `skills/af-derive-model/evals/evals.json` expectations for the convention
- [x] T029 [P] `docs/tech.md`, `docs/structure.md`, `docs/GLOSSARY.md` (domain, validation rule, table kind, public identifier, model package), `stacks/common/template/docs/{tech,structure}.md`, `stacks/common/template/AGENTS.md`
- [x] T030 `docs/roadmap.md`: US-29 `in-progress` with the split, the US-32 row (after the issue exists); review axis `data` after the coordinator's yes (`skills/af-code-review/references/axis-data.md`)
- [x] T032 Rewrite the eval fixtures in the convention (maintainer, D2): `skills/af-roadmap/evals/fixture/fixture.py` (`formula_data_model`, the p4 state also writes the package), `skills/af-code-review/evals/fixture.py` and `evals.json` (data defects M1/M2); the two `af-fastapi` fixtures move to US-32
- [ ] T031 Check SC-003: `factory init` a product, put the rental-desk example in it, and pass both `--check` commands without a `data-model:` block; prepare the squash title `feat!: #312 …` with a `BREAKING CHANGE:` footer naming the new DDL (research R8); run AGENTS.md "Checks" that apply (unit tests, generator tests, sync `--check`, MUST coverage, doc IDs, sources, spec artefacts, commits), the react and fastapi template smokes with `golden.py run`; remove scratch output

## Dependencies

Setup → Foundational → US2 (checks) → US1 (outputs need the checks' findings) → US3 → US4 →
Integration → Docs. T014's expected files come from T012/T013 and are then read line by line.
T022 and the US-32 roadmap row wait for the sub-issue number.

## Parallel examples

T002 ∥ T003; T008 ∥ T009; T015 ∥ T016 after T013; T028 ∥ T029.

## Implementation strategy

One pull request; the MVP order above keeps the tests green at each commit (legacy first, so the
current checks never break).
