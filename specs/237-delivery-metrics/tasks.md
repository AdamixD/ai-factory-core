# Tasks: Delivery metrics on the dashboard

**Input**: Design documents from `specs/237-delivery-metrics/` (spec.md, plan.md, research.md, data-model.md,
contracts/delivery.md, quickstart.md)
**Tests**: `scripts/tests/test_factory_dashboard.py` (synthetic repositories and a `gh` stub); Vitest for the
domain helpers and the pages; Playwright with axe and visual baselines for Delivery and Execution.

## Format: `[ID] [P?] [Story] Description`

## Phase 1: Setup

- [X] T001 ADR-0097 (proposed) and its index row in `docs/adr/` (the decision comes first)
- [X] T002 `actions: read` on the snapshot job of `.github/workflows/dashboard.yml`

## Phase 2: Foundational

- [X] T003 Schema 2 in `dashboard/dashboard.schema.json` (`schema` const 2, required `delivery` and its
  `$defs` of data-model.md) and `SCHEMA = 2` in `scripts/factory_dashboard.py`
- [X] T004 GitHub reads for the delivery in `scripts/factory_dashboard.py`: the GraphQL pull requests (3
  pages), all issues, the three run lists, each with its reason; `gh pr list` reads `body`; `GitHubCache.get`
  with a TTL, 600 s for the delivery
- [X] T005 `read_squashes()` in `scripts/factory_dashboard.py`: body and numstat of the integration branch's
  squash commits in one `git log`

## Phase 3: User Story 1 – The execution card (P1)

- [X] T006 [US1] Tests of the fact records (full path with a valid record, lean path with `Usage:` and
  `Review:` lines, an invalid record, `Usage: unknown (…)`, an open pull request, carried findings counted
  once, failed runs before the merge and the retention limit, GitHub unavailable) in
  `scripts/tests/test_factory_dashboard.py`
- [X] T007 [US1] `usage_of()`, `lean_review()`, `record_review()` and `fact()` in `scripts/factory_dashboard.py`
- [X] T008 [US1] The `Delivery` types and `SCHEMA = 2` in `dashboard/src/domain/dashboard.ts`; the shared rules
  (durations, missing values, the card's lookup by `pr` or `item`) in `dashboard/src/domain/delivery.ts` with
  `delivery.test.ts`
- [X] T009 [US1] `ExecutionPage.tsx` and `search.ts` in `dashboard/src/features/delivery/`; the route
  `delivery/execution` in `dashboard/src/app/routes.tsx`; the texts in `dashboard/src/lib/text/en.ts` and `pl.ts`
- [X] T010 [US1] Links "Execution card" from `WorkPage.tsx`, `PlanPage.tsx` and the graph's details in
  `GraphPage.tsx`

## Phase 4: User Story 2 – Aggregates in a window (P1)

- [X] T011 [US2] Tests of the windows (boundaries, medians odd and even, no sample, no release tag, offline,
  untyped issues) in `scripts/tests/test_factory_dashboard.py`
- [X] T012 [US2] `window()` and `delivery()` in `scripts/factory_dashboard.py`, joined into `build()`
- [X] T013 [US2] `DeliveryPage.tsx` (window switch, aggregate tiles with sample sizes, the window's merged
  pull requests) and the route and nav item `delivery`

## Phase 5: User Story 3 – AI review metrics (P2)

- [X] T014 [US3] Tests of first-round pass, mean rounds and P0/P1 per pull request (full and lean, no record)
  in `scripts/tests/test_factory_dashboard.py`
- [X] T015 [US3] The review part of `window()` and the AI review tiles of `DeliveryPage.tsx` (open deferred
  findings from `github.deferred`)

## Phase 6: Polish

- [X] T016 The fixture scenario with merges on several days, GitHub answers and a record; regenerate
  `dashboard/src/test/dashboard.fixture.json`; existing app tests follow schema 2
- [X] T017 [P] Page tests in `dashboard/src/app/Delivery.test.tsx`
- [X] T018 End-to-end states with axe in `dashboard/e2e/delivery.spec.ts`; baselines from the pinned
  container (`npm run e2e:update`); the existing baselines change with the new nav item, the regenerated
  fixture and the card link of Work in progress
- [X] T019 [P] Docs: `docs/tech.md`, `docs/structure.md`, `docs/GLOSSARY.md`; roadmap US-19 `done`, After
  `US-21`, notes cite ADR-0096 and ADR-0097
- [X] T020 Local checks of AGENTS.md (unit tests, dashboard lint/typecheck/test/build/e2e, contract check of a
  snapshot of core, doc IDs, sources, spec artefacts, commits)

## Dependencies

T001–T005 before the stories; US1 (T006–T010) before US2's page (T013 links the card); US3 after T012;
T016–T018 after the pages; T020 last.
