# Implementation Plan: Dashboard application, local mode and CI snapshot

**Branch**: `feat/235-dashboard-app` | **Date**: 2026-12-06 | **Spec**: [spec.md](spec.md)

## Summary

`dashboard/` is a Vite React application shaped like a product's `web/`: the catalogue copied
from `stacks/react/catalogue` at build time, the template's ESLint rules, Vitest, Playwright with
`e2e/state.ts` (axe, baselines in the pinned container). It reads `dashboard.json` (US-14) and
shows five views. `scripts/factory_dashboard.py` gains the local mode, a standard-library server.
`.github/workflows/dashboard.yml` tests the application, builds and checks the snapshot, and
publishes it to Pages from `develop` on pushes and on demand.

## Technical Context

Node 26 (`dashboard/.nvmrc`), the template's pinned packages (React 19, Vite 8, TanStack Router
and Table through the blocks, Base UI, Tailwind 4, Vitest 5, Playwright 1.65.1, axe), no new
runtime dependency; Python 3.11+ standard library for the server. Cytoscape.js comes with US-22.

## Constitution Check

| Principle | Result |
|---|---|
| I. Spec Kit path | Pass – full path, this directory |
| II. Specs history, `docs/` living | Pass – `docs/tech.md`, `docs/structure.md`, `AGENTS.md`, the baselines runbook |
| III. Stable IDs | Pass – cites FR-24, FR-33, ADR-0036, ADR-0037, ADR-0061, ADR-0062 |
| IV. No fork of Spec Kit | Pass |
| VI. Guardrails are checks | Pass – the catalogue's lint, axe and baselines run on the application in CI |
| VIII. English | Pass – the Polish dictionary is product text of the application (`src/lib/text/pl.ts`) |

## Design

1. **Catalogue without a second copy.** `scripts/catalogue.mjs` copies every file of
   `registry.json` to the place `factory init` puts it (`src/components/ui`, `.../blocks`,
   `src/styles`), without the blocks' own tests, before `dev`, `build`, `test`, `typecheck`, `lint`
   and `e2e`. The copies are git-ignored; Tailwind skips ignored files even under `@source`, so the
   copied `globals.css` gains `@source "../../../stacks/react/catalogue"` (the same classes). A
   catalogue change reaches the dashboard in the same commit; nothing to keep in sync.
2. **Template tooling.** `eslint.config.js`, `playwright.config.ts`, `vite.config.ts` (plus
   `base: "./"` for the Pages sub-path), `vitest.config.ts`, `tsconfig*.json`, `e2e/state.ts`,
   `scripts/{baselines,e2e-shots,check-bundle,check-licenses}.mjs` copied from
   `stacks/react/template`; `baselines.mjs` mounts the repository in the container (the catalogue
   lives outside `dashboard/`). `package.json` keeps the template's pins without MSW, YAML and the
   design.md linter.
3. **Layers.** `src/domain/dashboard.ts` (the contract's types and the rules the views share:
   Spec Kit position, board columns, progress, tones, GitHub links), `src/api/` (load, schema
   check, provider with the 5 s refresh while visible, unchanged content kept so nothing moves),
   `src/lib/` (texts en/pl, shared view pieces, the language choice), `src/features/<view>/`,
   `src/app/` (providers, routes with a hash history and translated titles, header actions).
4. **Views.** Overview (stage list, gate, epic and progress; gates, failing pull requests,
   collisions; next steps and ready items; release and changes since; locally the branch card),
   Plan (board, horizon toggle in the URL), Work in progress (collision alerts by kind; the
   data-table block with CI filter), Registers (four data tables, status filters from the values),
   My branch (Spec Kit stepper from `factory_status.py`'s `step`, artefacts, review, next, gates).
5. **Local mode.** `scripts/factory_dashboard.py` without `--json`/`--output` serves `--app`
   (default `dashboard/dist`) on 127.0.0.1:`--port` (8765) with `ThreadingHTTPServer`; GET
   `/dashboard.json` builds the document under a lock with one `GitHubCache` (60 s); pages are sent
   with `Cache-Control: no-cache`, the document with `no-store`. Without `index.html` it exits 2
   with `npm --prefix dashboard ci && npm --prefix dashboard run build`.
6. **Workflow.** `Dashboard app` (pull requests and on demand; the Playwright container,
   `AF_BASELINES`, the render-and-upload steps of the product workflow); `Dashboard snapshot` (all
   events; `--mode snapshot` with a read-only token; `check-contract.mjs`; build; artefact; on
   pushes and on demand the Pages artefact of `develop`); `Dashboard on Pages` (needs the snapshot;
   not on pull request events; only when the repository is not private; `pages: write`,
   `id-token: write`, environment `github-pages`). Actions pinned by SHA.
7. **Review routing.** `.factory/factory.yaml` file class `ui` gains `dashboard/src/**`,
   `dashboard/e2e/**`, `dashboard/index.html`, `dashboard/playwright.config.ts`;
   `uv run generator/factory_sync.py` regenerates `.factory/file-classes.json`.
   `scripts/tests/test_playwright_pins.py` covers the dashboard's pins and workflow.
8. **Tests.** Vitest: domain rules, loading and schema, the five views on the fixture, refresh
   with fake timers, the language switch; `contract.rules.test.ts` (the fixture against the
   schema, a broken document fails); Playwright: seventeen states in light and dark mode. The fixture
   `src/test/dashboard.fixture.json` is built by `scripts/factory_dashboard.py` on the synthetic
   repository of `scripts/tests/test_factory_dashboard.py`. Python: the local mode's tests in the
   same file.
9. **Docs.** `docs/tech.md` (application and local mode), `docs/structure.md`, `AGENTS.md`
   (checks), `docs/runbooks/visual-baselines.md` (the dashboard's baselines), roadmap US-21 in
   progress.

10. **App shell without an account** (review round 1, R1-6; the maintainer chose to fix the
    block here, 2026-12-06): `account` of the app-shell block becomes optional and the sidebar
    footer is left out without it; products and the template still pass one, so nothing changes
    for them (template smoke).

## Risks

- A catalogue change can break the dashboard's baselines: the `Dashboard app` job shows it on the
  pull request that changes the catalogue.
- The Pages site trails the open pull requests until the next merge (the trigger chosen above).
