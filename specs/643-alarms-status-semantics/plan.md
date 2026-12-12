# Implementation Plan: Alarms and status semantics on Overview, the registers, Delivery and Graph

**Branch**: `feat/643-alarms-status-semantics` | **Date**: 2026-12-11 | **Spec**: [spec.md](spec.md)

**Input**: Feature specification from `specs/643-alarms-status-semantics/spec.md`

## Summary

The dashboard applies T-99's colour budget to what needs attention. Overview lists every blocker – closed gates,
failing checks, collisions and the decisions waiting – as rows with a tone icon and T-99's tinted `StatusBadge`, and
draws the epic's progress as a grey catalogue progress bar. The registers mute and strike retired IDs, and Findings
shows per-severity `PriorityBadge`s from counts the contract now reads from each deferred-findings issue. Delivery's
tiles compare each measure with the previous window of the same length, which the contract now computes per window
(ADR-0115 proposed, refining ADR-0097), by a direction declared per measure; the merges and lead-time tiles carry a
grey sparkline built on a new catalogue chart component; review verdicts become status badges. The catalogue gains
`progress` and `chart` (shadcn CLI, recharts 3.8.0) and a core `sparkline` block; since product sync does not add npm
dependencies, the change is breaking (`feat!`) with a product-sync step. Research: [research.md](research.md);
contracts: [contracts/dashboard-delivery.md](contracts/dashboard-delivery.md),
[contracts/catalogue-parts.md](contracts/catalogue-parts.md); model: [data-model.md](data-model.md).

## Technical Context

**Language/Version**: TypeScript 6 / React 19.3.1 (catalogue, template, dashboard), Node 26; Python 3.12 (collector,
postprocess, generator tests)

**Primary Dependencies**: shadcn/ui on Base UI (`base-rhea`, CLI `shadcn@4.23.1`), Tailwind CSS 4, `lucide-react`
1.84.0, new `recharts` 3.8.0 and `react-is` (pinned); TanStack Router and Table (existing); `gh` CLI (collector)

**Storage**: `dashboard.json` (schema 2) written by `scripts/factory_dashboard.py`

**Testing**: Python `unittest` (`scripts/tests/test_factory_dashboard.py`), Vitest (dashboard unit and app tests,
catalogue block tests in the template smoke), Playwright with axe and visual baselines (dashboard `e2e/`, template
`e2e/catalogue.spec.ts`), generator tests (registry, `postprocess.py --check`), Ajv contract check

**Target Platform**: the dashboard in a browser (local mode and the GitHub Pages snapshot), light and dark mode;
products through init and sync

**Project Type**: web dashboard on a JSON contract, plus the component catalogue that reaches products

**Performance Goals**: Overview's first chunk without recharts (Delivery lazy; the execution card draws no chart); the motion
budget unchanged

**Constraints**: ADR-0097 (the contract computes the windows; `null` never 0); E8 (no motion from the chart), E10
(no status by colour alone, at most two hues besides grey); CSP of US-41 (inline styles allowed, nothing new
fetched); T-90 owns `WINDOWS` and the window selector; T-95 owns `WorkPage.tsx`, US-55 `PlanPage.tsx`; no edit of
`scripts/tracker_sync.py`, `scripts/merge-pr.sh`, `scripts/release.py`

**Scale/Scope**: 1 collector (two additions), schema and types, 5 dashboard pages (Overview, registers, Delivery,
execution card; Graph verified), 3 catalogue items, the showcase, 2 package manifests with lockfiles, docs, about 60
dashboard and a handful of template baselines

## Constitution Check

*GATE: Must pass before Phase 0 research. Re-check after Phase 1 design.*

| Principle | Check | Result |
|---|---|---|
| I Spec-driven | every step through its skill, on `feat/643-…` from `develop`, issue #643; tasks and implement after T-99 and T-95 merge | pass |
| II `docs/` is the living state | `docs/tech.md` (contract, Delivery, Overview, registers, catalogue), `design/DESIGN.md` (chart component), `docs/runbooks/product-sync.md`, ADR index, roadmap row T-100 `done` in the same pull request | pass |
| III Stable identifiers | ADR-0115 from the coordinator; no FR, NFR or CR added (FR-37 unchanged) | pass |
| IV No fork of Spec Kit | no file under `.specify/` edited except the ignored `feature.json` | pass |
| V One source, two agents | no policy or skill change; `factory_sync --check` stays clean | pass |
| VI Guardrails are checks | E10 is held by the existing lint rule and tests plus new unit tests (tones, comparisons, blockers); axe and baselines gate the look | pass |
| VII Decisions recorded | ADR-0115 proposed; the maintainer's answers in the spec's Clarifications | pass |
| VIII English, attributed | all artefacts in English; Polish only in `lib/text/pl.ts` and the catalogue's `pl` dictionary (data) | pass |
| Catalogue procedure (AGENTS.md) | CLI files only from `shadcn@4.23.1` in a scratch directory, `postprocess.py`, registry items, pinned dependencies with lockfiles, block test, showcase states, generator tests and template smoke | pass |
| Breaking change (ADR-0074) | title `feat!`, the product-sync step in the runbook and the description | pass |

Post-design re-check: unchanged – the contract stays schema 2 and additive; the new dependency is the only breaking
part and is marked.

## Project Structure

### Documentation (this feature)

```text
specs/643-alarms-status-semantics/
├── spec.md
├── plan.md
├── research.md
├── data-model.md
├── quickstart.md
├── contracts/
│   ├── dashboard-delivery.md
│   └── catalogue-parts.md
├── checklists/requirements.md
└── tasks.md             # /speckit-tasks, after T-99 and T-95 merge
```

### Source Code (repository root)

```text
scripts/
├── factory_dashboard.py             # delivery_window(end/start), previous per window; issue body → finding counts
└── tests/test_factory_dashboard.py  # previous windows, counts

dashboard/
├── dashboard.schema.json            # window.previous, $defs/previousWindow, issueRef.findings
├── package.json, package-lock.json  # recharts, react-is
├── src/domain/dashboard.ts          # PreviousWindow, IssueRef.findings, gateTone
├── src/domain/delivery.ts           # DIRECTIONS, compare(), dailySeries()
├── src/domain/*.test.ts             # tones, comparisons, series
├── src/features/overview/OverviewPage.tsx          # Blockers, progress bar
├── src/features/registers/RegisterPages.tsx        # struck IDs, severity column
├── src/features/delivery/DeliveryPage.tsx          # Change line, sparklines, verdict badges (not the selector)
├── src/features/delivery/ExecutionPage.tsx         # verdict badges
├── src/app/routes.tsx                              # Delivery lazy
├── src/app/*.test.tsx, src/test/dashboard.fixture.json
├── src/lib/text/en.ts, pl.ts
└── e2e/*.spec.ts, e2e/__screenshots__/             # states and baselines, light and dark

stacks/react/
├── catalogue/ui/progress.tsx, ui/chart.tsx          # from the CLI
├── catalogue/blocks/sparkline.tsx (+ .test.tsx)
├── catalogue/registry.json, catalogue/postprocess.py (if a literal needs a mapping)
├── template/package.json, package-lock.json        # recharts, react-is
└── template/src/app/CatalogueShowcase.tsx (+ its baselines)

docs/adr/ADR-0115-*.md, docs/adr/README.md, docs/tech.md, docs/runbooks/product-sync.md, design/DESIGN.md,
docs/roadmap.md (T-100 done)
```

**Structure Decision**: the existing layout – the collector and its tests in `scripts/`, the application in
`dashboard/` (domain rules in `src/domain`, pages in `src/features`), the catalogue in `stacks/react/catalogue` with its
showcase in the template.

## Implementation order (for tasks)

1. Contract: collector, schema, types, fixture, Python and Ajv tests (independent of the UI).
2. Catalogue: progress, chart, sparkline, registry, pins, showcase, generator tests, template smoke.
3. Dashboard domain: `gateTone`, `compare`, `DIRECTIONS`, `dailySeries` with unit tests.
4. Pages: Overview, registers, Delivery tiles and verdicts, execution card, the lazy Delivery route; texts in English and
   Polish.
5. Graph check, e2e states, baselines (CI or the pinned container), axe.
6. Docs and ADR-0115, roadmap row, product-sync step.

## Coordination

- T-90 (#577) edits `WINDOWS`, the window id enum and Delivery's selector in the same files: this change touches
  `delivery_window`, `build_delivery` and the tiles only; whichever merges second resolves the window id enum in the
  schema (the register merge driver does not cover JSON).
- Rebase on `develop` after T-99 and T-95 merge before `tasks`.

## Complexity Tracking

| Violation | Why Needed | Simpler Alternative Rejected Because |
|-----------|------------|-------------------------------------|
| A new runtime dependency (recharts) in the catalogue, breaking for products | the maintainer chose the chart component as the long-term base for charts | a hand-drawn SVG block would be a second chart path once products need charts |
