# Implementation Plan: One erwin-compatible data model convention and the generated model package (US-29, PR 1)

**Branch**: `feat/312-data-model-package` | **Date**: 2026-12-08 | **Spec**: [spec.md](spec.md)

**Input**: Feature specification from `specs/312-data-model-package/spec.md`

## Summary

Replace core's data model format by the one erwin-compatible convention of ADR-0068 and the
grilling of 2026-12-08: a shared module `scripts/data_model.py` parses `docs/data-model.md`,
applies the neutral domain catalogue and abbreviation list, adds the generated audit columns,
relationships and indexes, and runs one check per GR-DATA rule; `scripts/data_model_ddl.py`
writes the new PostgreSQL DDL and `scripts/data_model_package.py` writes the 11 CSV files of the
erwin Web Portal export and `model.json` (schema fixed here, read by US-30). The previous format
survives one release as `scripts/data_model_legacy.py` behind the marker line. The policy
`policies/data-model/POLICY.md` (GR-DATA-001…018), CI `Data model` and `Contract`, the sync
exemption and the sync step follow. The `fastapi` stack and golden slice rewrite is US-32
(the golden slice carries the marker meanwhile).

## Technical Context

**Language/Version**: Python 3.12 (standard library only in managed scripts; the generator keeps
PyYAML 6.0.4 via `uv run --with`)

**Primary Dependencies**: none new; PostgreSQL 16 in CI (existing `postgres:16.16` service)

**Storage**: files: `docs/data-model.md` (source), `docs/generated/schema.sql`,
`docs/generated/data-model/` (11 CSV + `model.json`)

**Testing**: `unittest` in `scripts/tests/` and `generator/tests/`; CI `Data model` on PostgreSQL 16;
init and template smokes; `golden.py run` (unchanged slice)

**Target Platform**: GitHub Actions `ubuntu-latest`, developer machines (macOS/Linux)

**Project Type**: CLI scripts and CI checks of a process repository (core and its products)

**Performance Goals**: `--check` on a 50-table model under 2 s (string work only)

**Constraints**: deterministic output (no clock, no randomness, fixed ordering); byte format of the
erwin export; no organisation values in core; file ownership of the parallel tracks (coordinator
2026-12-08: this track owns `scripts/data_model*.py`, `scripts/ci/check_contract.py`,
`scripts/ci/sync_exemption.py`, the `data-model` CI job, `stacks/*/golden/**`; one call line in the
sync generator; append-only in `stacks/common/stack.yaml` `managed:`; review skills are track D's)

**Scale/Scope**: ~1500 lines of new Python, ~60 tests, one policy (18 rules), one fixture of ~16
tables, docs and skill rewrites

## Constitution Check

| Principle | Status |
|---|---|
| I Spec-driven | full path: spec, plan, tasks, analyze, implement on `feat/312-…` |
| II `docs/` living state | `docs/tech.md`, `docs/structure.md`, `docs/GLOSSARY.md`, `docs/roadmap.md` (US-29, US-32 rows) in this PR; FR-42 stays `accepted` until US-32 merges |
| III Stable IDs | GR-DATA-001…018 new; no ADR/FR/CR numbers allocated by this PR (the coordinator allocates if needed) |
| IV No fork of Spec Kit | untouched |
| V One source, two agents | `skills/af-derive-model/`, `policies/data-model/POLICY.md`; generated files by `factory_sync.py` |
| VI Guardrails are checks | each GR-DATA MUST has one check, CI step names in the common layer and core tests named with the ID; `MUST coverage` |
| VII Decisions recorded | ADR-0068 (accepted); no new ADR: every choice is inside it or in the Clarifications |
| VIII English, attributed | yes; maintainer's answers recorded in English with his choices |

Gate: pass. Post-design re-check: pass (no new principle touched; the legacy module is the
one-release exception ADR-0068 point 11 names).

## Project Structure

### Documentation (this feature)

```text
specs/312-data-model-package/
├── spec.md, plan.md, research.md, data-model.md, quickstart.md
├── contracts/
│   ├── data-model.schema.json   # model.json schema (US-30 reads it); shipped as a managed file
│   ├── package-format.md        # the 11 CSV files
│   └── cli.md                   # commands, configuration, contract check, CI
├── checklists/requirements.md
├── tasks.md                     # /speckit-tasks
└── review.md                    # af-code-review rounds
```

### Source Code (repository root)

```text
scripts/
├── data_model.py              # NEW shared: parser, catalogues, config, generated content, GR-DATA checks, Model.to_json
├── data_model_ddl.py          # REWRITTEN: CLI; convention DDL; legacy dispatch
├── data_model_legacy.py       # NEW: today's data_model_ddl.py logic, unchanged (one release)
├── data_model_package.py      # NEW: CLI; 11 CSV + model.json; --check incl. schema.sql types
├── ci/check_contract.py       # + error 7 (GR-DATA-013)
├── ci/sync_exemption.py       # + docs/generated/data-model/** owned by sync
└── tests/
    ├── test_data_model.py           # NEW: format, catalogues, config, one test per GR-DATA MUST
    ├── test_data_model_package.py   # NEW: headers, byte format, ordering, determinism, golden fixture
    ├── test_data_model_legacy.py    # RENAMED from test_data_model_ddl.py: the previous format's tests (DDL and mode cases are in test_data_model_package.py)
    ├── test_check_contract.py       # + GR-DATA-013
    ├── test_sync_exemption.py       # + package paths
    └── fixtures/data-model/
        ├── export-headers.txt       # the 11 header lines of the reference export
        └── service-order/{data-model.md,factory.yaml,expected/}
generator/factory/
├── data_model.py              # NEW: regenerate the product's package during sync
└── product.py                 # + one call line in apply()
generator/tests/test_data_model_sync.py   # NEW
policies/data-model/POLICY.md  # NEW: GR-DATA-001…018
stacks/common/
├── stack.yaml                 # file class data += docs/generated/data-model/**; managed += data_model.py, data_model_legacy.py, data_model_package.py, data-model.schema.json
├── managed/ci.yml             # data-model job: both --check steps naming GR-DATA-001…012; Contract step names GR-DATA-013
├── managed/data-model.schema.json   # NEW (from contracts/), to .factory/schemas/
└── template/docs/{tech,structure}.md, template/AGENTS.md   # data model lines
stacks/fastapi/golden/docs/data-model.md   # + legacy marker naming US-32
skills/af-derive-model/{SKILL.md,references/data-model-format.md,evals/evals.json}
.github/workflows/ci.yml       # data-model job: example → DDL + package, PostgreSQL queries for identity/uuid/AK/IF/rules
docs/{tech.md,structure.md,GLOSSARY.md,roadmap.md}, policies/README.md (no list to change: directories are the list)
```

**Structure Decision**: scripts stay flat in `scripts/` as managed files today are; the shared
module is a sibling import (the commands run as `python3 scripts/<name>.py`, so `scripts/` is on
`sys.path`). The sync step is its own generator module with one call site (track B edits
`product.py` too).

## Phases

1. **Foundation** – `data_model_legacy.py` (move), `data_model.py` (catalogues, config, parser,
   names, generated content, `Model`, `to_json`), the schema file; tests for format and config.
2. **Checks** – the 13 MUST checks and the 014 WARN, one function and one test each.
3. **Outputs** – DDL (`data_model_ddl.py`), package (`data_model_package.py`), the service-order
   fixture and its expected files, header/byte/order/determinism tests, the rental-desk example
   rewrite; CI `Data model` (core and managed).
4. **Integration** – `check_contract.py` GR-DATA-013, `sync_exemption.py`, the sync step, file
   class, managed list, policy GR-DATA and `factory_sync.py`, `MUST coverage`, the golden marker.
5. **Docs and skills** – `af-derive-model`, evals' expectations, `docs/`, template docs, roadmap
   rows (US-29 in progress, US-32), review axis `data` after the coordinator's yes.
6. **Verification** – every check of AGENTS.md "Checks" that the change touches, the template
   smokes (react, fastapi with `golden.py run`), `af-code-review`, `af-pr`.

## Interfaces fixed for parallel work

- `model.json`: [contracts/data-model.schema.json](contracts/data-model.schema.json), `format: 1`.
  US-30 reads it from `docs/generated/data-model/model.json` and writes `<Model>_logical.svg` /
  `<Model>_physical.svg` next to it in its own files; `data_model_package.py --check` ignores
  `*.svg`. A manual placement for the diagrams is US-30's own input (not in `model.json`).
- US-32: the domain → PostgreSQL mapping (data-model.md §2), the audit column names and
  defaults (§4, R3, R12), the user table (`app_user`, `subject_id`-style natural key is the
  product's choice), the legacy marker it removes.

## Complexity Tracking

| Violation | Why Needed | Simpler Alternative Rejected Because |
|---|---|---|
| A legacy module kept beside the new one | ADR-0068 point 11: formula-maker syncs before it migrates | dropping the old format now would block formula-maker's sync |
