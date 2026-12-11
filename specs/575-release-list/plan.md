# Implementation Plan: Every change since the latest release on Overview (#575)

**Branch**: `fix/575-release-list` | **Date**: 2026-12-11 | **Spec**: [spec.md](spec.md)

**Input**: Feature specification from `specs/575-release-list/spec.md`

## Summary

The dashboard contract counts every change since the latest release tag and lists up to 1,000 of them
(100 without a tag), giving the true count in the new `release.since_total`. Overview's Release section
replaces its bare list of 10 with the catalogue's data table in client mode (25 rows by default, row
count, page of pages, search, a type filter, URL state on `/`), and its count line uses the true total,
saying in words when the list is cut. Research: [research.md](research.md); the contract change:
[data-model.md](data-model.md) and [contracts/release.md](contracts/release.md); how to check it:
[quickstart.md](quickstart.md).

## Technical Context

**Language/Version**: Python 3.14 standard library (`scripts/factory_dashboard.py`); TypeScript 5 /
React 19 (`dashboard/`, Node 26)

**Primary Dependencies**: the catalogue's data-table block (`DataTable` client mode, `tableSearch`,
`textColumn`, `dateColumn`) and the navigation block's `routeSearch` (TanStack Router behind the
catalogue adapters, ADR-0035); zod for the URL state (through `tableSearch`)

**Storage**: `dashboard.json` (schema 2), described by `dashboard/dashboard.schema.json`

**Testing**: `scripts/tests/test_factory_dashboard.py` (unittest, temporary repositories; the fixture
drift test); Vitest + Testing Library (`dashboard/src/app/*.test.tsx`); Playwright with axe and visual
baselines (`dashboard/e2e/`)

**Target Platform**: the static dashboard (local `factory dashboard` and the CI snapshot on Pages)

**Project Type**: a core tool (contract script) and its web application

**Performance Goals**: none new; the history loop already walks every commit of `develop` once

**Constraints**: client mode holds at most 1,000 rows (UX-TABLE-05); schema stays 2 (additive);
shared files (`dashboard.schema.json`, `src/test/dashboard.fixture.json`, `src/lib/text/*`,
`src/app/routes.tsx`) get only additive, local edits because other dashboard work runs in parallel
(Bug #564 and Task #565 on Delivery and the execution card, #576 with #574 on the registers, #579 on the shell)

**Scale/Scope**: one contract field, one section of one page; `develop` has 62 changes since `v0.3.5`

## Constitution Check

*GATE: Must pass before Phase 0 research. Re-check after Phase 1 design.*

- I (spec-driven, built with itself): full path, spec 575, Bug #575 under E7 – pass.
- II (`docs/` living state): `docs/tech.md`'s contract paragraph names `release.since_total` and both
  caps in the same pull request; specs 200 and 235 stay as merged records – pass.
- III (stable IDs): no new FR, NFR, CR or ADR; cites FR-33, ADR-0062, UX-TABLE-01/02/05 – pass.
- IV (no fork of Spec Kit): nothing under `.specify/` except the ignored `feature.json` – pass.
- V (one source): the dashboard is core's own application; no generated file changes – pass.
- VI (guardrails are checks): contract tests (cap, total, no tag), the schema validation of the
  fixture, application tests, axe and visual baselines in CI – pass.
- VII (decisions recorded): the spec's Clarifications (feature grilling, the coordinator as the
  maintainer's proxy for E7) and issue #575 – pass.
- VIII (English, attributed): artefacts in English; the Polish dictionary is data in its language –
  pass.

Post-design re-check: unchanged (the design adds no dependency, no route and no generated file).

## Project Structure

### Documentation (this feature)

```text
specs/575-release-list/
├── spec.md
├── plan.md
├── research.md
├── data-model.md
├── quickstart.md
├── contracts/release.md
├── checklists/requirements.md
└── tasks.md            # /speckit-tasks
```

### Source Code (repository root)

```text
scripts/
├── factory_dashboard.py                 # SINCE_LIMIT 1000 (tag), SINCE_LIMIT_UNTAGGED 100, since_total
└── tests/test_factory_dashboard.py      # caps and totals, with and without a tag
dashboard/
├── dashboard.schema.json                # release.since_total (required, integer ≥ 0)
├── src/domain/dashboard.ts              # Dashboard["release"].since_total
├── src/test/dashboard.fixture.json      # regenerated (since_total: 5)
├── src/features/overview/OverviewPage.tsx  # Release: count line + DataTable
├── src/features/overview/search.ts      # new: overviewSearch = tableSearch({ filters: ["type"] })
├── src/app/routes.tsx                   # "/" gets routeSearch(overviewSearch)
├── src/app/Overview.test.tsx            # new: 59 changes, paging from the URL, filter, search, cut lines
├── src/lib/text/en.ts, pl.ts            # overview: table texts, cut lines, "No type"
└── e2e/overview.spec.ts                 # three release states (the section as a region); baselines from CI
docs/tech.md                             # the contract paragraph
```

**Structure Decision**: the existing contract script and dashboard application; the new Overview
URL state follows the pattern of `features/<page>/search.ts` used by Work, Plan, Delivery and the
registers. Application tests go to a new `src/app/Overview.test.tsx` (as `Delivery.test.tsx` and
`Graph.test.tsx`) so `App.test.tsx`, which other work touches, only keeps its count assertion.

## Complexity Tracking

None: no constitution check fails.
