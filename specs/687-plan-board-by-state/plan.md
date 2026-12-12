# Implementation Plan: Plan shows every open item by its live state, the horizon only a filter

**Branch**: `feat/687-plan-board-by-state` | **Date**: 2026-12-12 | **Spec**: [spec.md](spec.md)

**Input**: Feature specification from `/specs/687-plan-board-by-state/spec.md`

## Summary

Plan stops filtering by the roadmap horizon. It shows every open roadmap item and every open rowless Bug and Task in
five columns by its computed state (ADR-0117): To do, Defined, In progress, In review, Done. The deferred-findings
Tasks are hidden behind a count. Cards are sorted by epic and row, carry an epic label, and say what they wait for.
Filters for epic, horizon and type, and the Done column's period, live in the URL. The Done column needs to know which
release first contained each merge. The collector therefore lists the release tags with their dates (`release.tags`)
and gives every merged pull request its first release by containment (`merged[].released_in`). This is additive in
schema 2, and US-56 reuses it. Overview replaces its three readers of Now (the Epic row, the stage progress and the
Ready list) with one panel. The panel lists the epics with their progress, filtered by the epic's state, and each epic
expands to its items. Records: CR-033 (proposed) on FR-33. No ADR: ADR-0062's contract grows additively.

## Technical Context

**Language/Version**: Python 3.12 (standard library) for `scripts/`; TypeScript 5 / React 19 for `dashboard/`

**Primary Dependencies**: git (already used); the catalogue's Card, Badge, ToggleGroup, Select, Collapsible,
Progress and the `StatusBadge` block; TanStack Router and zod for the URL; no new dependency

**Storage**: N/A. Reads git tags and history.

**Testing**: unittest (`scripts/tests`), vitest (`dashboard/src`), Playwright with axe and visual baselines
(`dashboard/e2e`)

**Target Platform**: The local dashboard (`factory dashboard`) and the CI snapshot on Pages, in core and in products

**Project Type**: CLI scripts and a single-page app, in core, managed into products

**Performance Goals**: The collector adds one `git rev-list` per release tag, each bounded by the earlier tags. The
live layer adds no request.

**Constraints**:
- `dashboard.json` stays schema 2 (additive);
- the colour budget of ADR-0113 and T-100's status semantics (ADR-0115, proposed);
- only catalogue components and tokens (T-104 restyles them);
- reduced motion (ADR-0036);
- the URL holds every filter (UX-FILTER-01).

**Scale/Scope**: About 165 roadmap rows, 1,000 issues, 280 merged pull requests and 11 tags on core

## Constitution Check

*GATE: Must pass before Phase 0 research. Re-check after Phase 1 design.*

| Principle | Check | Result |
|---|---|---|
| I Spec-driven | Spec Kit steps for #687 on `feat/687-plan-board-by-state`; Sources filled | pass |
| II `docs/` is the living state | `docs/tech.md` (contract, Plan, Overview), the roadmap row and CR-033 in this pull request | pass |
| III Stable identifiers | CR-033 from `scripts/next_id.py` against `develop` and the open pull requests | pass |
| IV No fork of Spec Kit | nothing under `.specify/` changes | pass |
| V One source, two agents | no generated file edited | pass |
| VI Guardrails are checks | the release rule and the board's selection are unit tests; the pages have e2e and axe | pass |
| VII Decisions recorded | CR-033 (proposed); the contract change sits within ADR-0062 (research R1) | pass |
| VIII English, attributed | artefacts in English; the maintainer's answers in the Clarifications | pass |

Re-check after design: pass. No violation, so Complexity Tracking stays empty.

## Project Structure

### Documentation (this feature)

```text
specs/687-plan-board-by-state/
├── spec.md
├── plan.md
├── research.md
├── data-model.md
├── quickstart.md
├── contracts/dashboard-release.md
├── checklists/requirements.md
└── tasks.md
```

### Source Code (repository root)

```text
scripts/
├── factory_dashboard.py           # release.tags, merged[].released_in (read_history)
└── tests/test_factory_dashboard.py

dashboard/
├── dashboard.schema.json          # release.tags, merged[].released_in (additive)
├── src/domain/
│   ├── dashboard.ts               # types; boardColumns (5), epicsOfRows, waitsFor, epicProgress;
│   │                              # currentEpic/currentEpics/stageProgress removed when unused
│   ├── board.ts                   # new: the board's cards, filters and the Done period
│   └── board.test.ts              # new
├── src/features/plan/
│   ├── PlanPage.tsx               # the board, filters, the Done period, hidden findings
│   └── search.ts                  # epic, horizon, type, done
├── src/features/overview/
│   ├── OverviewPage.tsx           # the Epics and items panel replaces Epic, progress and Ready
│   ├── EpicsPanel.tsx             # new
│   └── search.ts                  # + epics (the epic-state filter)
├── src/lib/text/{en,pl}.ts        # the texts
├── src/test/                      # the fixture document gains tags and released_in
└── e2e/{plan,overview,live}.spec.ts and their baselines
docs/tech.md
docs/requirements/changes.md       # CR-033 (proposed)
docs/roadmap.md                    # US-59 done
```

**Structure Decision**: The board's selection moves out of `dashboard.ts` into a new pure module `board.ts`, because
it grows (filters, period, sort, waits-for) and is tested on its own. The page stays a renderer. The collector change
stays in `read_history`, which already computes `release.latest` by containment.

## Complexity Tracking

None.
