# Implementation Plan: Dashboard graph tab

**Branch**: `feat/236-dashboard-graph` | **Date**: 2026-12-06 | **Spec**: [spec.md](spec.md)

## Summary

The Graph tab reads `graph` of `dashboard.json` (US-14) and never lays out more than the
neighbourhood or the trace of the selected node. A pure module computes the default node, the
filters, the neighbourhood, the trace layers and the search; a thin component hands the result to
Cytoscape.js with deterministic layouts; a details panel and a list of the shown nodes make it
usable without the canvas. The fixture of the application gets a generator in the contract
script's tests (#249).

## Technical Context

Node 26, the application of US-21 (React 19, TanStack Router search schemas with zod, the
catalogue's components and blocks, Vitest, Playwright with axe and baselines). One new runtime
dependency: `cytoscape` 3.35.0 (MIT, its own TypeScript types), pinned exactly. No change to the
contract, the schema or `scripts/factory_dashboard.py`.

## Constitution Check

| Principle | Result |
|---|---|
| I. Spec Kit path | Pass – full path, this directory |
| II. Specs history, `docs/` living | Pass – `docs/tech.md`, roadmap through `af-roadmap` |
| III. Stable IDs | Pass – cites FR-34, ADR-0036, ADR-0037, ADR-0062; the fixture uses FR-90, FR-91, NFR-90 |
| IV. No fork of Spec Kit | Pass |
| VI. Guardrails are checks | Pass – lint, licences, axe and baselines cover the tab; the fixture drift test |
| VIII. English | Pass – Polish only in `src/lib/text/pl.ts` |

## Design

1. **Pure graph module** (`src/features/graph/graph.ts`): an index of the contract's nodes and
   edges (adjacency both ways, edge kind and direction); `defaultNode` (locally the item whose
   issue is the branch's issue, else `status.roadmap.epic`, else the first item); `visible`
   (type set, horizon set – nodes without horizons pass –, status toggle hiding statuses starting
   with `deprecated`, `superseded` or `rejected`; the selected node always passes);
   `neighbourhood(node, depth)` by breadth-first search over visible nodes, with the count of
   neighbours the filters hide; `trace(node)` over the layers requirement/change (0), adr (1),
   spec (2), pull-request (3), file (4): upstream follows edges to strictly lower layers,
   downstream to strictly higher ones, in either edge direction; more than 40 files of one pull
   request become one node `files:<pr>`; `search(query)` over ID, label and title, ranked ID
   prefix first. Types only, no React; unit-tested on the fixture and small graphs.
2. **URL** (`src/features/graph/search.ts`): `node`, `depth` (1 | 2), `types`, `horizons`,
   `all` (show deprecated and superseded), `view` (`neighbourhood` | `trace`) and `files` (the pull
   request whose collapsed files the details list; review R1-8), each with a
   zod `catch` default, like the other views.
3. **Canvas** (`GraphCanvas.tsx`): creates one Cytoscape instance per mount, replaces the elements
   when the shown set changes, and lays out deterministically – `concentric` by distance from the
   selected node for the neighbourhood, `preset` positions (column per layer, rows by ID) for the
   trace – with animation off. Styles read the organisation tokens from the computed style of the
   document (`--chart-1…5`, `--primary`, `--info`, `--muted-foreground` for the types, with a shape
   per type so colour is not the only cue; `--success`, `--warning`, `--info`, `--border` and a
   dashed border for the statuses) and are rebuilt when the theme changes. The canvas container is
   `role="img"` with a text summary; tapping a node selects it. Loaded with the route through a
   lazy import, so Cytoscape is its own chunk.
4. **Page** (`GraphPage.tsx`): toolbar (search combobox, view and depth toggles, type and horizon
   filters, status toggle), canvas with the legend, details panel (fields, links to GitHub and to
   the file on the repository's default branch, neighbours by edge kind and direction, every file
   of a pull request from `merged[].files` or `github.pull_requests[].files`) and the list of shown
   nodes grouped by type, keyboard-operable. Empty and unknown-node states from the catalogue's
   blocks. Texts in `en.ts` and `pl.ts`.
5. **Routes**: `/graph` in the Repository group of the navigation with a lucide icon.
6. **Fixture** (#249): the synthetic repository of `scripts/tests/test_factory_dashboard.py` uses
   FR-90, FR-91 and NFR-90; a test builds the fixture's scenario, writes the fixture with
   `DASHBOARD_FIXTURE_UPDATE=1` and fails on drift otherwise.
7. **Tests**: Vitest for the module (default node, filters, depth, trace, collapse, search) and
   the page with the canvas mocked (list, details, URL); Playwright `e2e/graph.spec.ts` with axe
   and baselines (neighbourhood, filtered, trace, details, light and dark).
8. **Docs**: `docs/tech.md` (Cytoscape.js and the tab); roadmap US-22 through `af-roadmap`.

## Risks

- Canvas rendering differs between machines: baselines come only from the pinned container or
  CI, as for every other view.
- A dense node at depth 2 can still be large (core's ADR-0062: about 200 nodes); acceptable at
  depth 2 by the maintainer's choice, the default stays 1.
