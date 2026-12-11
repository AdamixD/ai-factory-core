# Implementation Plan: One-word register statuses and a Relations column (#576, #574)

**Branch**: `feat/576-register-status-relations` | **Date**: 2026-12-11 | **Spec**: [spec.md](spec.md)

**Input**: Feature specification from `specs/576-register-status-relations/spec.md`

## Summary

One splitter for register rows, `cells()` in `scripts/ci/check_doc_ids.py`, splits on `|` not
preceded by `\` (the rule of `scripts/merge_registers.py`); `register_rows`, `check_changes`, a new
cell-count rule of CI `Document IDs` and the dashboard contract all use it. The contract reads a
requirement's leading fields from the first cells and its Source and Status from the last two, so a
malformed row is never shifted (Bug #574); the three register rows FR-43, FR-46, FR-48 escape their
`|` as `\|`. The contract then gives each requirement the status word of `check_doc_ids.REQ_STATUS`,
`replaced_by`, and `relations`; each ADR and change request gets `relations` too (T-89). The app
renders the word, a Relations column with links (graph node, ADR file, GitHub issue) on the three
register pages, a lifecycle-ordered status filter, and a Requirements search over Source. Schema 2,
additive (ADR-0062, ADR-0097).

## Technical Context

**Language/Version**: Python 3.12 (standard library) for the check and the contract; TypeScript 5 /
React 19 for `dashboard/` (Node 26)

**Primary Dependencies**: none new; the catalogue's data table (`stacks/react/catalogue/blocks/data-table`,
unchanged), TanStack Router `Link` for the graph links

**Storage**: files: `docs/requirements/requirements.md`, `docs/requirements/changes.md`,
`docs/adr/ADR-*.md`; the contract `dashboard.json`

**Testing**: `unittest` (`scripts/tests/test_check_doc_ids.py`, `scripts/tests/test_factory_dashboard.py`
with the fixture scenario), Vitest (`dashboard/src/**/*.test.ts(x)`), Playwright e2e with axe and
visual baselines (`dashboard/e2e/registers.spec.ts`)

**Target Platform**: CI (GitHub Actions), the local mode `factory dashboard`, the Pages snapshot; products
through the managed `check_doc_ids.py`, `factory_dashboard.py` and the dashboard bundle

**Project Type**: CLI checks + a static web application on a JSON contract

**Performance Goals**: none new; the parsing is linear in the register (≈ 100 rows)

**Constraints**: standard library only in `scripts/`; `check_doc_ids.py` keeps no new import that its
importers (`check_roadmap.py`, products) lack; the app only renders (ADR-0097); shared files
(`dashboard.schema.json`, the fixture, `lib/text/*`, `domain/dashboard.ts`) get additive local edits;
no register line changes apart from the three escaped cells

**Scale/Scope**: 3 Python files, 1 schema, 4–5 app files, 2 docs sections, 3 register cells

## Constitution Check

*GATE: Must pass before Phase 0 research. Re-check after Phase 1 design.*

- I. Spec-driven: full path, every step invoked as its skill; spec directory with spec, plan, tasks. ✓
- II. `docs/` living state: `docs/tech.md` (Dashboard contract, Dashboard application, the
  `Document IDs` rule) in the same pull request. ✓
- III. Stable identifiers: no new FR/NFR/ADR/CR; the register's IDs and statuses are unchanged (three
  cells escape a character, the wording is the same). ✓
- IV. No fork of Spec Kit: nothing under `.specify/` is touched. ✓
- V. One source, two agents: no skill, agent or instruction changes. ✓
- VI. Guardrails are checks: the cell-count rule is a deterministic CI check (`Document IDs`); no
  `MUST` rule is added. ✓
- VII. Decisions recorded: the grilling's answers are feature-scoped (spec Clarifications); no ADR. ✓
- VIII. English, attributed: artefacts in English; the Polish dictionary gains the new labels (data in
  Polish). ✓

Post-design re-check: unchanged, all pass.

## Project Structure

### Documentation (this feature)

```text
specs/576-register-status-relations/
├── plan.md              # this file
├── research.md          # Phase 0
├── data-model.md        # Phase 1: the register row, the relation, the status word
├── quickstart.md        # Phase 1: how to verify
├── contracts/
│   └── dashboard-registers.md   # the contract's register fields (schema 2, additive)
├── checklists/requirements.md
└── tasks.md             # /speckit-tasks
```

### Source Code (repository root)

```text
scripts/ci/check_doc_ids.py          # cells(), unescape(), the cell-count rule; register_rows/check_changes use cells()
scripts/factory_dashboard.py         # read_requirements, read_changes, read_adrs, link_registers(); graph node status
scripts/tests/test_check_doc_ids.py
scripts/tests/test_factory_dashboard.py   # register shapes, statuses, relations, fixture scenario
docs/requirements/requirements.md    # FR-43, FR-46, FR-48: `<ci\|base merge>`
docs/tech.md                         # Dashboard contract, Dashboard application, Document IDs
dashboard/dashboard.schema.json      # relation, replaced_by, relations (additive)
dashboard/src/domain/dashboard.ts    # Relation types, lifecycle order
dashboard/src/features/registers/RegisterPages.tsx   # Relations column, filter order, search
dashboard/src/features/registers/relations.ts(+ .test.ts)  # pure rules: link targets, filter options
dashboard/src/lib/text/en.ts, pl.ts  # labels (additive)
dashboard/src/test/dashboard.fixture.json   # regenerated by the fixture test
dashboard/src/app/App.test.tsx, dashboard/e2e/registers.spec.ts (+ baselines from CI)
```

**Structure Decision**: the existing layout; one new pure module in `features/registers/` so the
link and order rules are unit-tested without rendering.

## Complexity Tracking

No violations.
