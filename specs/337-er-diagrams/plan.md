# Implementation Plan: Logical and physical ER diagrams of the data model package (US-30)

**Branch**: `feat/337-er-diagrams` | **Date**: 2026-12-08 | **Spec**: [spec.md](spec.md)

**Input**: Feature specification from `specs/337-er-diagrams/spec.md`

## Summary

A new managed script `scripts/data_model_diagram.py` reads `docs/generated/data-model/model.json`
(format 1, US-29) and the optional hand-written placement `docs/data-model-layout.json`, and
writes `<Model>_logical.svg` and `<Model>_physical.svg` next to the CSV files. It builds the two
views (FR-004, FR-005), measures boxes with built-in Calibri-compatible metrics, places tables on
a grid (subject-area bands, layered by relationships, barycentre ordering; FR-008), routes every
line on an 8 px grid with a negotiated-congestion A* search that never enters a box (FR-008), lints
the geometry (GR-DATA-019, FR-010) and renders deterministic SVG in the reference examples' style
(FR-006, FR-007). `--check` compares bytes; `--write-layout` writes the placement. The policy gains
GR-DATA-019/020, `af-derive-model` gains the commands and a handoff checklist, the data model
format links the diagrams instead of its Mermaid diagram, and CI, the managed list and product sync
get one line each once US-29 PR 1 has merged.

## Technical Context

**Language/Version**: Python 3.12, standard library only (managed script, FR-016)

**Primary Dependencies**: none; reads `model.json` written by `scripts/data_model_package.py` (US-29)

**Storage**: files: input `docs/generated/data-model/model.json`, optional `docs/data-model-layout.json`
(product-owned); output `docs/generated/data-model/<Model>_logical.svg`, `<Model>_physical.svg`

**Testing**: `unittest` in `scripts/tests/test_data_model_diagram.py`; expected SVGs of the
service-order fixture in `scripts/tests/fixtures/data-model/service-order/expected/data-model/`;
CI `Data model` (core: the format's example and the fixture; products: `--check`); `MUST coverage`

**Target Platform**: GitHub Actions `ubuntu-latest`, developer machines (macOS/Linux)

**Project Type**: CLI script and CI check of a process repository (core and its products)

**Performance Goals**: both diagrams of the service-order fixture (16 tables, 47 relationships, 25 of
them audit) in under 3 s on a developer machine and under 10 s on a CI runner (SC-003); the
prototype takes ~1.2 s locally

**Constraints**: byte-identical output across runs and machines (no clock, no installed fonts, no
hash-order iteration, integer grid coordinates, fixed number formatting); the reference examples'
look (Clarifications); no organisation values; new files only until US-29 PR 1 merges, then one-line
hooks in shared files (coordinator 2026-12-08)

**Scale/Scope**: ~1100 lines of Python, ~40 tests, 2 expected SVGs, 2 policy rules, skill and
format edits, ~6 one-line hooks

## Constitution Check

| Principle | Status |
|---|---|
| I Spec-driven | full path on `feat/337-er-diagrams`: specify, clarify, plan, tasks, analyze, implement |
| II `docs/` living state | `docs/tech.md` (script row), `docs/structure.md` (placement file, SVGs), `docs/roadmap.md` (US-30 state) in this PR |
| III Stable IDs | GR-DATA-019, GR-DATA-020 (allocated by the coordinator); no ADR/FR/CR |
| IV No fork of Spec Kit | untouched |
| V One source, two agents | `skills/af-derive-model/`, `policies/data-model/POLICY.md`; generated copies by `factory_sync.py` |
| VI Guardrails are checks | GR-DATA-019 MUST: `--check` in core and product CI `Data model` steps named with the ID, tests named with the ID; GR-DATA-020 SHOULD (eye check, guidance) |
| VII Decisions recorded | inside ADR-0068 point 9; choices in the Clarifications and `research.md`; no new ADR |
| VIII English, attributed | yes; the maintainer's answers quoted in his words where they are his choice |

Post-design re-check: unchanged – the design adds no dependency, no generated file outside the
package directory and no new decision beyond ADR-0068.

## Project Structure

### Documentation (this feature)

```text
specs/337-er-diagrams/
├── spec.md
├── plan.md
├── research.md
├── data-model.md
├── quickstart.md
├── contracts/
│   ├── cli.md              # command, options, exit codes, messages, CI and sync hooks
│   ├── layout-file.md      # docs/data-model-layout.json
│   └── svg.md              # what the SVG holds and how it looks
├── checklists/requirements.md
└── tasks.md
```

### Source Code (repository root)

```text
scripts/data_model_diagram.py                      # new, managed: views, metrics, layout, router, lint, SVG, CLI
scripts/tests/test_data_model_diagram.py           # new
scripts/tests/fixtures/data-model/service-order/expected/data-model/
    Service Order Desk_logical.svg                  # new expected outputs (US-29's fixture, new files)
    Service Order Desk_physical.svg
policies/data-model/POLICY.md                      # + GR-DATA-019, GR-DATA-020 (after US-29 merges)
skills/af-derive-model/SKILL.md                    # Derive step 5, Change step 3, ## Handoff checklist
skills/af-derive-model/references/data-model-format.md   # Mermaid → SVG links; placement file
stacks/common/stack.yaml                           # managed: + scripts/data_model_diagram.py; class data: + docs/data-model-layout.json
stacks/common/managed/ci.yml                       # data-model job: + GR-DATA-019 step
.github/workflows/ci.yml                           # core data-model job: + diagram steps
generator/factory/data_model.py                    # sync: run the diagram script after the package
docs/tech.md, docs/structure.md, docs/roadmap.md   # rows
```

**Structure Decision**: one stdlib script beside US-29's scripts, as ADR-0068 point 9 asks ("in
their own files"); it imports nothing from `scripts/data_model.py`, so it depends only on the
`model.json` contract. Hooks in shared files land after US-29 PR 1 is on `develop`.

## Phases

1. **Core script** (new files only): views, metrics, placement, router, lint, SVG, CLI, tests,
   expected fixture SVGs.
2. **Policy, skill, format** (shared with US-29, after its merge): GR-DATA-019/020, skill steps and
   handoff checklist, format links and placement file, docs rows.
3. **Hooks** (after US-29 PR 1 merged and this branch updated onto `develop`): managed list, file
   class, product CI step, core CI steps, sync call; init and template smokes.

## Complexity Tracking

None: no constitution violation.
