---
description: "Tasks of US-30: ER diagrams of the data model package"
---

# Tasks: Logical and physical ER diagrams of the data model package (US-30)

**Input**: `specs/337-er-diagrams/` (spec, plan, research, data-model, contracts, quickstart)

**Tests**: requested (constitution VI and ADR-0058: GR-DATA-019 is a MUST with a check and tests
named with its ID; SC-001, SC-002).

## Format: `[ID] [P?] [Story] Description`

## Phase 1: Setup

- [x] T001 Confirm `scripts/tests/fixtures/data-model/service-order/expected/data-model/model.json` (US-29's fixture output) is format 1 and current (`python3 scripts/data_model_package.py --check` with the fixture's model and configuration); the tests read it, and this feature only adds SVGs beside it

## Phase 2: Foundational (blocks every story)

- [x] T002 `scripts/data_model_diagram.py`: module docstring (US-30, ADR-0068 point 9, FR-42, GR-DATA-019), constants of contracts/svg.md and research.md R2 (grid, row rhythm, sizes, colours, dash), the metric tables and `text_width()` (research.md R1)
- [x] T003 `scripts/data_model_diagram.py`: `load_model()` – read `model.json`, refuse `format` ≠ 1 or a missing key with a message naming the field (contracts/cli.md)
- [x] T004 `scripts/data_model_diagram.py`: `build_view()` – boxes, rows and lines per data-model.md `View`, `Box`, `Line` (row text `View.row text`, colour `View.row colour`, ends `Line.parent_end` / `Line.child_end`, subtype group as one net), and `measure()` per research.md R2 with box growth for enough line ends
- [x] T005 `scripts/data_model_diagram.py`: `place_auto()` per research.md R3 (bands, ranks, barycentre, user table at the left edge of the physical diagram) and `geometry()` (cells → pixels for a gap)
- [x] T006 `scripts/data_model_diagram.py`: `Router` per research.md R4 (flat grid, ring of ends, negotiated A*, nets, self relationships, subtype ends) and the gap loop
- [x] T007 `scripts/data_model_diagram.py`: `lint()` per research.md R6 and contracts/cli.md messages (data-model.md `Finding`)
- [x] T008 `scripts/data_model_diagram.py`: `render()` per contracts/svg.md (deterministic order and formatting, research.md R5)

## Phase 3: User Story 1 – the diagrams (P1)

**Goal**: both SVGs for any valid `model.json`. **Independent test**: the fixture's two diagrams
equal the committed expected files and pass the lint.

- [x] T009 [US1] `scripts/data_model_diagram.py`: `main()` – options and default paths, writing both files only when the bytes change, messages and exit codes of contracts/cli.md (default mode)
- [x] T010 [P] [US1] `scripts/tests/test_data_model_diagram.py`: views (logical hides technical tables and audit columns and their lines; physical shows all; row texts `(FK)`, `(IF1,AK1.1)`, `(AK1.2)`; FK colour; end kinds from cardinality and null option; dashed non-identifying; the user table alone in the leftmost column of the physical diagram), metrics, subtype symbol (X only when exclusive), self relationship, one-table model without lines, and the script imports only standard-library modules (FR-016)
- [x] T011 [US1] Generate `Service Order Desk_logical.svg` and `Service Order Desk_physical.svg` into `scripts/tests/fixtures/data-model/service-order/expected/diagrams/` (beside, not inside, US-29's expected package, whose golden test lists that directory); test: regenerating gives identical bytes twice and equals the files (SC-001), and takes under 10 s (SC-003; the local target of 3 s is the plan's)
- [x] T012 [US1] Visual check of both fixture SVGs against the reference examples (contracts/svg.md; rendered to PNG locally, not committed); fix what differs

## Phase 4: User Story 2 – CI keeps the diagrams true (P1)

**Goal**: `--check` and the lint fail with GR-DATA-019. **Independent test**: each defect and each
stale or orphan file gives exactly its finding.

- [x] T013 [US2] `scripts/data_model_diagram.py`: `--check` (missing, differing, orphan diagrams; no write) per contracts/cli.md
- [x] T014 [P] [US2] `scripts/tests/test_data_model_diagram.py`: `test_gr_data_019_*` – one test per error kind (overlap, line through a box, through a name, shared segment, end off border, shared end point, subtype net exempt), each warning (crossings, long line), stale diagram, orphan diagram, no model and no diagram passes, exit codes

## Phase 5: User Story 3 – manual placement (P2)

**Goal**: pinned cells and `--write-layout`. **Independent test**: pinned tables keep their cells;
the written placement reproduces the automatic diagrams; invalid files fail.

- [x] T015 [US3] `scripts/data_model_diagram.py`: `load_layout()` and `apply_layout()` per contracts/layout-file.md (validation messages, per-diagram overrides, collisions to the next free column) and `--write-layout`
- [x] T016 [P] [US3] `scripts/tests/test_data_model_diagram.py`: placement round trip, two pinned tables, every error of contracts/layout-file.md, a placement that forces wider gaps

## Phase 6: User Story 4 – policy, skill and format (P3; after US-29 PR 1 is on `develop`)

- [x] T017 [US4] `policies/data-model/POLICY.md`: GR-DATA-019 (MUST) and GR-DATA-020 (SHOULD) with examples and rationale, appended after GR-DATA-018; run `uv run generator/factory_sync.py`
- [x] T018 [US4] `skills/af-derive-model/SKILL.md`: the diagram command and `--check` in Derive step 5, step 8 and Change step 3; the visual check citing GR-DATA-020 and the placement file in the handoff checklist (US-29 had meanwhile added it as Derive step 10, so the item replaces its Mermaid item there instead of a new section); `skills/af-derive-model/evals/evals.json` if an eval names the steps
- [x] T019 [US4] `skills/af-derive-model/references/data-model-format.md`: replace the Mermaid `erDiagram` of the rental-desk example and the Parts row by links to `generated/data-model/<Model>_logical.svg` and `_physical.svg`; a section on `docs/data-model-layout.json` (contracts/layout-file.md); the fixture's `data-model.md` follows; `scripts/data_model.py` no longer requires the Mermaid diagram and warns on a leftover one (coordinator 2026-12-08: the direct consequence of Q11; US-29 finished), with its test

## Phase 7: Hooks (after US-29 PR 1 is on `develop` and this branch updated)

- [x] T020 `stacks/common/stack.yaml`: `managed:` + `scripts/data_model_diagram.py`; file class `data` + `docs/data-model-layout.json`
- [x] T021 `stacks/common/managed/ci.yml`: job `data-model`, step `GR-DATA-019 …` running `python3 scripts/data_model_diagram.py --check` after the package step (contracts/cli.md)
- [x] T022 `.github/workflows/ci.yml`: job `data-model`: generate and `--check` the format example's diagrams; `--check` the fixture's expected diagrams (step names cite GR-DATA-019)
- [x] T023 `generator/factory/data_model.py`: run `scripts/data_model_diagram.py` after the package script; test in `generator/tests/` beside the package test
- [x] T024 `docs/tech.md`, `docs/structure.md` (placement file, SVGs), `docs/roadmap.md` (US-30 state) rows citing FR-42, ADR-0068

## Phase 8: Polish

- [ ] T025 Run every check of AGENTS.md "Checks" that the change touches (unit tests, `factory_sync.py --check`, `check_must_coverage.py --list`, `check_doc_ids.py`, `check_sources.py`, init and template smokes) and quickstart.md steps 1–6
- [ ] T026 `af-code-review` round(s) in `specs/337-er-diagrams/review.md`; `af-pr` draft; tell the coordinator the branch is ready

## Dependencies

Phase 2 before every story; T002 → T003 → T004 → T005 → T006 → T007 → T008 (one file, in order).
US1 (T009–T012) before US2 (T013–T014) and US3 (T015–T016). Phases 6 and 7 wait for US-29 PR 1 on
`develop`. Phase 8 last.

## Parallel opportunities

Tests T010, T014 and T016 are in one test file but in separate test classes: write each with its
story. Phases 6 and 7 touch different files and may run in either order once unblocked.

## Implementation strategy

MVP = Phases 1–4 (the diagrams and GR-DATA-019's check) in new files only; then US3; then the
shared-file phases after US-29 merges.
