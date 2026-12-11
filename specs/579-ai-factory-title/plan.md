# Implementation Plan: "AI Factory" in the sidebar header, the repository in a line under each page header (#579)

**Branch**: `feat/579-ai-factory-title` | **Date**: 2026-12-11 | **Spec**: [spec.md](spec.md)

**Input**: Feature specification from `specs/579-ai-factory-title/spec.md`

## Summary

The dashboard's sidebar header shows "AI Factory" and the mode instead of `owner/repo`; a new
repository line under every routed page's header names the repository (linked), the document's
branch and commit and its time ("Generated …" for a CI snapshot, "Updated …" locally), which leaves
the header bar. The browser tab reads `<page> · AI Factory · <repo>`. The change stays in
`dashboard/` (no catalogue block, no contract change): one `PageHeading` in `src/lib/view.tsx`
wraps the catalogue's `PageHeader` with a `RepositoryLine`, and every page uses it.

## Technical Context

**Language/Version**: TypeScript 6 / React 19.3 (the dashboard application, Node 26)

**Primary Dependencies**: the organisation catalogue (`AppShell`, `PageHeader`, `Skeleton`),
TanStack Router (document title through the shell's `appName`), Tailwind CSS 4.3 (`wrap-anywhere`)

**Storage**: N/A (reads `dashboard.json`, schema 2, unchanged)

**Testing**: Vitest + Testing Library (unit), Playwright with axe and visual baselines in the pinned
container (end-to-end, ADR-0037)

**Target Platform**: browsers, the local mode (`factory dashboard`) and the CI snapshot on Pages

**Project Type**: web application (a static React bundle, US-17)

**Performance Goals**: none new (one more line per page from data already loaded)

**Constraints**: no catalogue change (ADR-0036; products get the catalogue unchanged); no arbitrary
Tailwind values (lint); English and Polish texts; WCAG 2.1 AA (axe in every state)

**Scale/Scope**: 11 routed pages, 8 page files, 2 text dictionaries, ~130 visual baselines retaken

## Constitution Check

*GATE: Must pass before Phase 0 research. Re-check after Phase 1 design.*

- I (spec-driven, built with itself): full path, spec 579, Task #579 under E7 – pass.
- II (`docs/` living state): `docs/tech.md`'s "Dashboard application and local mode" paragraph gains
  the sidebar header, the repository line and the tab title in the same pull request; earlier specs
  stay as merged records – pass.
- III (stable IDs): no new FR, NFR, CR or ADR; cites FR-33, ADR-0035/0036/0037/0062/0084,
  UX-STATE-03, UX-NAV-02; roadmap row T-91 through `af-roadmap` – pass.
- IV (no fork of Spec Kit): nothing under `.specify/` except the ignored `feature.json` – pass.
- V (one source): the dashboard is core's own application; no generated file changes – pass.
- VI (guardrails are checks): unit tests of the line, the sidebar header and the title; an
  end-to-end overflow check at 375 px on every routed page; axe and baselines in CI – pass.
- VII (decisions recorded): the spec's Clarifications (feature grilling, the coordinator as the
  maintainer's proxy for E7) – pass.
- VIII (English, attributed): artefacts in English; the Polish dictionary is data in its language –
  pass.

Post-design re-check: unchanged (the design adds no dependency, no route, no contract field and no
catalogue change).

## Project Structure

### Documentation (this feature)

```text
specs/579-ai-factory-title/
├── plan.md              # This file
├── research.md          # Phase 0
├── data-model.md        # Phase 1: the line's view of the document
├── quickstart.md        # Phase 1: how to see and check it
├── contracts/
│   └── shell.md         # Phase 1: the visible texts (sidebar, line, tab title)
└── tasks.md             # Phase 2 (/speckit-tasks)
```

### Source Code (repository root)

```text
dashboard/
├── src/
│   ├── app/
│   │   ├── routes.tsx           # sidebar name "AI Factory", appName "AI Factory · <repo>", no Freshness
│   │   ├── Header.tsx           # Freshness removed (LocaleSwitch stays)
│   │   └── Shell.test.tsx       # new: sidebar header, repository line, document title
│   ├── lib/
│   │   ├── view.tsx             # new PageHeading + RepositoryLine (freshness text moved here)
│   │   └── text/{en,pl}.ts      # app.name "AI Factory"
│   └── features/
│       ├── overview/OverviewPage.tsx      # PageHeader → PageHeading
│       ├── plan/PlanPage.tsx              # PageHeader → PageHeading
│       ├── work/WorkPage.tsx              # PageHeader → PageHeading
│       ├── delivery/DeliveryPage.tsx      # PageHeader → PageHeading
│       ├── delivery/ExecutionPage.tsx     # PageHeader → PageHeading
│       ├── graph/GraphPage.tsx            # PageHeader → PageHeading
│       ├── registers/RegisterPages.tsx    # PageHeader → PageHeading (four registers)
│       └── branch/BranchPage.tsx          # PageHeader → PageHeading
└── e2e/
    ├── shell.spec.ts            # new: 60-character name at 375×812, no sideways scroll, every page;
    │                            # checkState of Overview on a phone and of a line without an address or a branch
    └── __screenshots__/         # every changed baseline retaken (e2e:update in the pinned container,
                                 # confirmed by CI; e2e:accept on a difference) and the two new states
docs/tech.md                     # one sentence in "Dashboard application and local mode"
docs/roadmap.md                  # row T-91 (af-roadmap)
```

**Structure Decision**: the existing `dashboard/` application; the shared piece goes to
`src/lib/view.tsx`, where the pieces every view shares live (`PanelSource`, `WithDashboard`), so the
feature pages can import it (they do not import `src/app/`).

## Complexity Tracking

No violations.
