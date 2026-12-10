# Implementation Plan: Delivery metrics on the dashboard

**Branch**: `feat/237-delivery-metrics` | **Date**: 2026-12-10 | **Spec**: [spec.md](spec.md)

## Summary

`scripts/factory_dashboard.py` adds the required part `delivery` to `dashboard.json` (schema 2): one fact
record per open or merged pull request of the integration branch – times, size, review, tasks, failed CI
runs and the usage from US-20's execution record or `Usage:` line – and the aggregates of three windows
(since the latest release, 30, 90 days), each median with its sample size. GitHub adds one GraphQL query
for the pull requests, one issue list and three run lists, cached 10 minutes in the local mode. The
dashboard application reads schema 2 and gets two pages: Delivery (`/delivery`, the window switch, the
aggregate and AI review tiles, the window's merged pull requests) and Execution (`/delivery/execution?pr=` or
`?item=`, the card), linked from Delivery, Work in progress, the Plan board and the graph's details.
ADR-0097 records the definitions.

## Technical Context

**Language/Version**: Python 3.11+ standard library (the contract script); TypeScript 6 / React 19 (the
application, as `dashboard/package.json` pins).

**Primary Dependencies**: `scripts/execution_record.py` (imported read-only: `problems`, `SCHEMA`,
`VERSION`, `STEPS`, `tokens`), `scripts/ci/check_review_record.py` (`rounds`, `findings_table`, `columns`,
`CARRIED`, `LEAN_REVIEW`), `gh`, `git`; the catalogue (card, tabs or toggle group, table, badge) and the
router's `routeSearch`.

**Storage**: none; reads git, the repository's files and GitHub.

**Testing**: `unittest` (`scripts/tests/test_factory_dashboard.py`: synthetic repositories, the `gh` stub
extended with `api graphql`, `issue list --state all` and `run list`); Vitest (domain helpers, pages);
Playwright with axe and visual baselines rendered in the pinned container (`npm run e2e:update`).

**Target Platform**: the local mode (`factory dashboard`) and the CI snapshot on Pages.

**Project Type**: core tooling (script + web application).

**Performance Goals**: a snapshot build adds at most 8 GitHub calls (3 GraphQL pages, ≤ 2 issue pages, 3
run lists of ≤ 10 pages); the local mode reads them at most every 10 minutes.

**Constraints**: standard library only in the script; deterministic apart from `generated.at`; unknown is
`null`, never 0; no secret or session content (the record holds none).

**Scale/Scope**: core has ~210 merged pull requests; one record of ~1 KB each.

## Constitution Check

- I (spec-driven): full path, spec 237 with `spec.md`, `plan.md`, `tasks.md`; grilling round 1 answered
  2026-12-10 (Clarifications); clarify found nothing open.
- II (`docs/` living state): `docs/tech.md` (contract and application sections), `docs/structure.md`
  (schema 2, the delivery pages), `docs/GLOSSARY.md` (dashboard contract, execution card, delivery window),
  `docs/roadmap.md` (US-19 `done`, After `US-21`, notes cite ADR-0096 and ADR-0097), ADR-0097 and its index
  row. FR-37 `implemented` (ADR-0076: FR statuses follow their items).
- III (IDs): ADR-0097 reserved by the coordinator; no new FR.
- IV (no fork of Spec Kit): no Spec Kit file touched.
- V (one source, two agents): no skill or generated file changes.
- VI (guardrails): no new rule; GR-SEC-001/004 honoured (no token printed or stored).
- VII (decisions recorded): ADR-0097 `proposed`.
- VIII (English): yes; the Polish dictionary of the application is data in its language; fixtures synthetic.

No violations. Re-checked after the design: unchanged.

## Design

| File | Change |
|---|---|
| `scripts/factory_dashboard.py` | `SCHEMA = 2`; `read_delivery_github()` (GraphQL, issues, runs, each with its own reason); `read_squashes()` (body and numstat of the integration branch's squash commits); `usage_of()`, `lean_review()`, `record_review()`, `fact()`, `window()`, `delivery()`; `GitHubCache.get(..., ttl)` with `DELIVERY_TTL = 600`; `gh pr list` also reads `body` (the open pull requests' `Usage:` lines); size and first commit of open pull requests come from the GraphQL query |
| `dashboard/dashboard.schema.json` | `schema` const 2, required `delivery` with `$defs` `delivery-source`, `fact`, `usage`, `usage-tool`, `usage-step`, `window`, `median` |
| `.github/workflows/dashboard.yml` | `actions: read` on the snapshot job |
| `scripts/tests/test_factory_dashboard.py` | delivery tests (facts, record and line, windows, offline, failures, carried findings, cache TTL); the fixture scenario gets merges on several days, GitHub answers and a record |
| `dashboard/src/test/dashboard.fixture.json` | regenerated |
| `dashboard/src/domain/dashboard.ts` | `SCHEMA = 2`, the `Delivery` types, `perWeek`, `rate` helpers |
| `dashboard/src/domain/delivery.ts` (+ test) | formatting rules shared by the pages: durations, "unknown"/"no data"/"unavailable", the card's lookup by `pr` or `item` |
| `dashboard/src/features/delivery/` | `DeliveryPage.tsx`, `ExecutionPage.tsx`, `search.ts` |
| `dashboard/src/app/routes.tsx` | nav item Delivery, routes `delivery` and `execution` |
| `dashboard/src/features/work/WorkPage.tsx`, `plan/PlanPage.tsx`, `graph/GraphPage.tsx` | a link "Execution card" |
| `dashboard/src/lib/text/en.ts`, `pl.ts` | the texts |
| `dashboard/src/app/*.test.tsx` | page tests |
| `dashboard/e2e/delivery.spec.ts` + `__screenshots__/delivery.spec.ts/` | states: Delivery per window, without GitHub, the card full path, lean, no data, an item with two pull requests, the empty card; baselines from the pinned container |
| `docs/adr/ADR-0097-…md`, `docs/adr/README.md` | the decision and its index row |
| `docs/tech.md`, `docs/structure.md`, `docs/GLOSSARY.md`, `docs/roadmap.md` | as in the Constitution Check |

Flow of a build: `build()` reads the history as today, then `read_squashes()` once; GitHub through the cache
(`("delivery", offline)`, TTL 600); `delivery()` joins the specs (spec directory → pull request), the squash
bodies, the open pull requests of `github` and the GitHub answers into fact records, then computes the
windows from them, the tags and the issues.

## Project Structure

### Documentation (this feature)

```text
specs/237-delivery-metrics/
├── spec.md
├── plan.md
├── research.md
├── data-model.md
├── contracts/delivery.md
├── quickstart.md
├── checklists/requirements.md
└── tasks.md
```

### Source Code (repository root)

```text
scripts/factory_dashboard.py
scripts/tests/test_factory_dashboard.py
dashboard/dashboard.schema.json
dashboard/src/domain/{dashboard.ts,delivery.ts,delivery.test.ts}
dashboard/src/features/delivery/{DeliveryPage.tsx,ExecutionPage.tsx,search.ts}
dashboard/src/app/{routes.tsx,Delivery.test.tsx}
dashboard/e2e/delivery.spec.ts
.github/workflows/dashboard.yml
```

**Structure Decision**: the existing script and application; one new feature folder in the application.

## Complexity Tracking

None.
