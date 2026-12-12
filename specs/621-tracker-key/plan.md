# Implementation Plan: The external tracker's ticket key next to items, issues and pull requests

**Branch**: `feat/621-tracker-key` | **Date**: 2026-12-11 | **Spec**: [spec.md](spec.md)

**Input**: Feature specification from `specs/621-tracker-key/spec.md`

## Summary

The bot (`scripts/tracker_sync.py`) adds the register's Ref → `{key, state}` map as `tickets` to its JSON
report of modes `project` and `full`. The dashboard build (`scripts/factory_dashboard.py`) reads that report
with Bug #619's run selection in `scripts/tracker_read.py` (`read_report`, extended to pass the tickets and
the report's target through), keeps this repository's entries keyed by the dashboard's labels (`T-96`,
`#619`) and writes `tracker` into `dashboard.json` – `null` without the overlay, else the site, project,
tickets, availability, reason and source run. The app renders the key once, in T-95's owner view
(`dashboard/src/lib/owner-view.tsx`): a muted mono link to `<site>/browse/<KEY>` after each item and epic ID,
and a one-line notice "Jira keys: <reason>" on Work and Delivery when the map is unavailable. ADR-0116
(proposed) records that the dashboard reads the key map from the bot's report, never from Jira.

## Technical Context

**Language/Version**: Python 3.12 standard library (the scripts); TypeScript 5 / React 19 (the dashboard app,
Node 26)

**Primary Dependencies**: `gh` (GitHub CLI) for runs and artifacts; the app's catalogue (`ExternalLink`,
`Alert`) and lucide icons only

**Storage**: N/A – the bot's register stays in Jira user properties; the map travels in the report artifact
`tracker-sync-report` and in `dashboard.json`

**Testing**: `unittest` (`scripts/tests/test_tracker_sync.py`, `test_tracker_read.py`,
`test_factory_dashboard.py`); Vitest and Playwright with axe and visual baselines in `dashboard/`; the
contract check `dashboard/scripts/check-contract.mjs` against `dashboard/dashboard.schema.json`

**Target Platform**: GitHub Actions (`tracker-sync`, `dashboard` snapshot), a maintainer's machine (local
mode), browsers (the app)

**Project Type**: core tooling (managed scripts) plus a web application (the dashboard)

**Performance Goals**: one `gh run list` and one `gh run download` per build for the key map, besides the
status's own read of the same report (`factory_status.read_tracker`, without the map); the local mode reads
the map at most every 10 minutes (`DELIVERY_TTL`)

**Constraints**: no call to Jira from CI, the build or the page (FR-49, ADR-0078); nothing read without
`external-tracker: jira`; additive contract change in schema 2; standard library only in the managed scripts

**Scale/Scope**: a register of a few hundred Refs; two pages (Work, Delivery) and the execution card

## Constitution Check

*GATE: Must pass before Phase 0 research. Re-check after Phase 1 design.*

- I (spec-driven, built with itself): full path, spec 621, Task #621, grilled with the coordinator as PO
  proxy – pass.
- II (`docs/` living state): `docs/tech.md` (the dashboard contract and the tracker report),
  `docs/runbooks/jira-overlay.md` (the report's `tickets`), the ADR index and the roadmap row T-96 `done` in
  the same pull request – pass.
- III (stable IDs): ADR-0116 allocated by the coordinator; no new FR, NFR or CR; cites FR-33, FR-37, FR-49,
  FR-57, ADR-0062, ADR-0078, ADR-0079, ADR-0110 – pass.
- IV (no fork of Spec Kit): nothing under `.specify/` except the ignored `feature.json` – pass.
- V (one source): no generated file changes; the managed scripts and the bundle reach products through the
  release and one sync – pass.
- VI (guardrails are checks): no guardrail changes; the contract check validates the fixture, Python and app
  tests cover the behaviour, e2e with axe the views – pass.
- VII (decisions recorded): ADR-0116 `proposed` (refines ADR-0062, ADR-0078); feature decisions in the spec's
  Clarifications and research.md – pass.
- VIII (English, attributed): artefacts in English; the Polish dictionary is data in its language – pass.

Re-check after Phase 1: unchanged – pass.

## Project Structure

### Documentation (this feature)

```text
specs/621-tracker-key/
├── plan.md
├── research.md
├── data-model.md
├── quickstart.md
├── contracts/
│   ├── report-tickets.md      # the bot report's `tickets`
│   └── dashboard-tracker.md   # `dashboard.json` `tracker` and its rendering
├── checklists/requirements.md
└── tasks.md                   # /speckit-tasks
```

### Source Code (repository root)

```text
scripts/
├── tracker_sync.py            # Report.tickets, filled from the register in project and full (report section)
├── tracker_read.py            # read_report passes `tickets` and `target` of the report through
├── factory_dashboard.py       # read_tracker(), `tracker` in build(), cached DELIVERY_TTL
└── tests/
    ├── test_tracker_sync.py
    ├── test_tracker_read.py
    └── test_factory_dashboard.py
dashboard/
├── dashboard.schema.json      # `tracker` (required, null or object), $defs tracker, ticket
├── src/domain/dashboard.ts    # Tracker, Ticket types; jiraUrl(), ticketOf()
├── src/lib/owner-view.tsx     # TicketLink after RefLink and in OwnerBadges; TrackerNotice
├── src/lib/view.tsx           # ExternalLink's `muted` look for the key
├── src/test/tracker.ts        # the Jira tracker of the unit and e2e tests
├── src/lib/text/{en,pl}.ts    # owner.ticket, tracker.unavailable
├── src/features/work/WorkPage.tsx          # renders TrackerNotice (one line)
├── src/features/delivery/DeliveryPage.tsx  # renders TrackerNotice (one line)
├── src/test/dashboard.fixture.json         # `tracker: null`
├── src/**/*.test.tsx          # key rendering, notice, null tracker
└── e2e/                       # keys on Work and Delivery, the unavailable notice; new baselines
docs/
├── adr/ADR-0116-*.md, adr/README.md
├── tech.md, runbooks/jira-overlay.md
└── roadmap.md                 # T-96 done
```

**Structure Decision**: The existing core layout. The key is rendered in one component of T-95's owner view,
so Work, Delivery and the execution card change only by the notice line; Plan (US-55), Overview (T-100), the
Delivery window list (T-90) and the state rule (US-55) are untouched.

## Complexity Tracking

No constitution violations.
