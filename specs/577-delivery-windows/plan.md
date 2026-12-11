# Implementation Plan: Delivery windows of 1 and 7 days

**Branch**: `feat/577-delivery-windows` | **Date**: 2026-12-11 | **Spec**: [spec.md](spec.md)

**Input**: Feature specification from `specs/577-delivery-windows/spec.md`

## Summary

Delivery gains the windows of the last 1 and 7 days (T-90, FR-37 as CR-030 amends it). The collector's
window list grows from `release`, `30`, `90` to `release`, `1`, `7`, `30`, `90`; every window keeps
ADR-0097 decision 4's rules, so the new ones need no new computation. The dashboard document stays
schema 2 with the two ids added to the window id enum. The application extends its window list and
URL values (`1d`, `7d`), shows a rate per week only for a window longer than 7 days, and below 640 px
replaces the window toggle buttons with the catalogue's select. Texts, tests, the fixture, the
technical documentation and the Delivery baselines follow.

## Technical Context

**Language/Version**: Python 3.14 (collector `scripts/factory_dashboard.py`, standard library); TypeScript
6 / React 19 (dashboard, `dashboard/`), Node 26

**Primary Dependencies**: the UI catalogue (`stacks/react/catalogue/ui/`: `toggle-group`, `select`,
copied into `dashboard/src/components/` at build), zod (URL state), TanStack Router through the
`navigation` block

**Storage**: N/A (the collector writes `dashboard.json`; the application reads it)

**Testing**: `unittest` (`scripts/tests/test_factory_dashboard.py`), Vitest + Testing Library
(`dashboard/src/**/*.test.ts(x)`), Playwright with axe and visual baselines (`dashboard/e2e/`)

**Target Platform**: the local dashboard and the snapshot job in products (browser, 375 px to desktop)

**Project Type**: web application (collector script + single-page application)

**Performance Goals**: no new GitHub reads; two more windows over the same fact records (≤ 300 pull
requests) cost microseconds

**Constraints**: schema 2 additive (ADR-0074, "Not breaking:" line); catalogue components unchanged
(FR-20, ADR-0031); no change to cards, badges or other pages (T-95, T-99, T-100 own them)

**Scale/Scope**: one collector constant and its tests, one schema enum, one page's selector and rate
lines, two dictionaries, the fixture, e2e and unit tests, `docs/tech.md`

## Constitution Check

*GATE: Must pass before Phase 0 research. Re-check after Phase 1 design.*

| Principle | Check | Result |
|---|---|---|
| I. Spec-driven | Full path: spec, clarify, plan, tasks, analyze, implement on `feat/577-delivery-windows` | pass |
| II. `docs/` is the living state | FR-37 (CR-030), `docs/requirements/changes.md`, `docs/GLOSSARY.md`, `docs/tech.md` change in this pull request | pass |
| III. Stable identifiers | CR-030 from the coordinator; FR-37 amended in place on the maintainer's acceptance (ADR-0076 rule 13), no new FR | pass |
| IV. No fork of Spec Kit | No file under `.specify/` edited | pass |
| V. One source, two agents | No skill, agent or policy changes | pass |
| VI. Guardrails are checks | No rule added; existing CI (`Dashboard`, e2e, `Commit messages`, breaking check) covers the change | pass |
| VII. Decisions recorded | No new architectural decision: ADR-0097's rules hold, its window list grows through CR-030 (named in its Impact) | pass |
| VIII. English, attributed | Code and docs in English; the Polish dictionary stays Polish (ADR-0036) | pass |
| Quality gates | `af-code-review` with axes spec, standards, contract and ui (screenshots, new Delivery baselines from the pinned container or CI) | pass |

Post-design re-check: pass (the design adds no dependency, no new file outside the feature's area, and
uses the catalogue's `Select` as shipped).

## Project Structure

### Documentation (this feature)

```text
specs/577-delivery-windows/
├── plan.md              # This file
├── research.md          # Phase 0
├── data-model.md        # Phase 1
├── quickstart.md        # Phase 1
├── contracts/
│   └── windows.md       # the window ids, URL values and the rate rule
├── checklists/requirements.md
└── tasks.md             # /speckit-tasks
```

### Source Code (repository root)

```text
scripts/
├── factory_dashboard.py                 # WINDOWS gains ("1", 1), ("7", 7)
└── tests/test_factory_dashboard.py      # the five windows; positional lookups by id
dashboard/
├── dashboard.schema.json                # window id enum + "1", "7"
├── src/domain/dashboard.ts              # WINDOW_IDS
├── src/domain/delivery.ts               # perWeek: null for a window of at most 7 days
├── src/domain/delivery.test.ts
├── src/features/delivery/search.ts      # WINDOW_PARAMS, the URL enum
├── src/features/delivery/DeliveryPage.tsx  # the toggle group from sm, the select below sm
├── src/lib/text/en.ts, pl.ts            # window labels, noRelease
├── src/app/Delivery.test.tsx
├── src/test/dashboard.fixture.json      # windows "1" and "7"
└── e2e/delivery.spec.ts + __screenshots__/delivery.spec.ts/   # new baselines, 375 px check
docs/tech.md                             # the window list and the rate rule
```

**Structure Decision**: the existing collector and dashboard layout; no new module. The selector stays
in `DeliveryPage.tsx` beside the page heading.

## Complexity Tracking

No violations.
