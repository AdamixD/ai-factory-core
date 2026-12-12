---

description: "Tasks of #643: alarms and status semantics on Overview, the registers, Delivery and Graph"
---

# Tasks: Alarms and status semantics on Overview, the registers, Delivery and Graph

**Input**: Design documents from `specs/643-alarms-status-semantics/`

**Prerequisites**: [plan.md](plan.md), [spec.md](spec.md), [research.md](research.md), [data-model.md](data-model.md),
[contracts/dashboard-delivery.md](contracts/dashboard-delivery.md), [contracts/catalogue-parts.md](contracts/catalogue-parts.md),
[quickstart.md](quickstart.md)

**Tests**: requested by the spec (FR-017 collector tests, FR-020 e2e states and baselines, SC-002 axe, SC-004 the
direction cases), so each story has its test tasks.

**Organization**: by user story; the branch is rebased on `develop` with T-99 (#642), T-90 (#672) and T-95 (#659).

## Format: `[ID] [P?] [Story] Description`

- **[P]**: can run in parallel (different files, no dependency on an unfinished task)
- **[Story]**: the user story of spec.md (US1–US5)

---

## Phase 1: Setup (shared infrastructure)

**Purpose**: the new dependency and the fixture the stories share

- [X] T001 Generate `progress` and `chart` with the pinned CLI (`shadcn@4.23.1`, style base-rhea) in a scratch
  directory outside the repository and note the versions of `recharts` and `react-is` it pins (research.md R6;
  contracts/catalogue-parts.md)
- [X] T002 Pin `recharts` 3.8.0 and the noted `react-is` in `stacks/react/template/package.json` and
  `dashboard/package.json`, refresh both `package-lock.json` files with `npm install --package-lock-only` (Node 26),
  and confirm their licences pass the template's licence check

---

## Phase 2: Foundational (blocking prerequisites)

**Purpose**: the contract additions every page reads; no story's page work starts before T003–T009

- [X] T003 Write the failing collector tests in `scripts/tests/test_factory_dashboard.py`: a previous window for every
  entry of `WINDOWS` with `start`/`end`/`seconds` per data-model.md `PreviousWindow.start`, `PreviousWindow.end`,
  `PreviousWindow.seconds`; measures over `(start, end]` per `PreviousWindow.merges`, `PreviousWindow.lead_time`,
  `PreviousWindow.change_failure`, `PreviousWindow.review`; `previous` null without a tag; no `id`, `release` or
  `cost` in it; `finding_counts` with a table, without one, with reordered columns and with non-severity rows
  (data-model.md `SeverityCounts.P0`–`SeverityCounts.P3`); and keep T-90's `test_short_window_bounds` unchanged
- [X] T004 In `scripts/factory_dashboard.py` add keyword-only `*, bounds=None` to `delivery_window` and compute
  `previous` in `build_delivery` for each window with a start by calling it with `(start − seconds, start]`, writing
  data-model.md `PreviousWindow.start`, `PreviousWindow.end`, `PreviousWindow.seconds`, `PreviousWindow.merges`,
  `PreviousWindow.releases`, `PreviousWindow.lead_time`, `PreviousWindow.restore`, `PreviousWindow.change_failure`,
  `PreviousWindow.review` (research.md R1–R2; contracts/dashboard-delivery.md "`$defs/window` gains `previous`")
- [X] T005 In `scripts/factory_dashboard.py` add `finding_counts(body)` (Severity column found by header, rows P0–P3
  only, `None` when no row counts; data-model.md `SeverityCounts.P0`–`SeverityCounts.P3`; research.md R4), add `body` to the open-issue list's `--json` fields and write
  `findings` on every `github.deferred` entry only (contracts/dashboard-delivery.md "`$defs/issueRef` gains
  `findings`")
- [X] T006 Extend `dashboard/dashboard.schema.json`: `$defs/previousWindow`, required `previous` on `$defs/window`,
  optional `findings` on `$defs/issueRef`; schema stays 2 (research.md R5)
- [X] T007 [P] Add `PreviousWindow`, `Window.previous?` and `IssueRef.findings?` to `dashboard/src/domain/dashboard.ts`
  (optional so an older document reads as `null`; research.md R5)
- [X] T008 Update `dashboard/src/test/dashboard.fixture.json`: previous windows that make the tiles better, worse,
  equal and missing; deferred issues with counts and one with `null`; proposed ADRs, CRs and requirements; a
  `clarification-due` gate; validate it with `node dashboard/scripts/check-contract.mjs`
- [X] T009 Run the collector tests and the contract check on a live document (quickstart.md 1–2)

**Checkpoint**: the contract carries previous windows and severity counts; pages can start

---

## Phase 3: User Story 1 – Overview says what blocks us as an alarm (P1) 🎯 MVP

**Goal**: every blocker is an exception with a tone icon and a tinted badge; the stage panel stays calm.

**Independent Test**: Overview with the fixture in both modes (spec.md US1).

- [X] T010 [P] [US1] Write unit tests of `gateTone` in `dashboard/src/domain/dashboard.test.ts` (or the domain
  test beside it): every `blocks` value destructive, `clarification-due` warning (data-model.md `Blocker.tone`)
- [X] T011 [US1] Add `gateTone(gate)` to `dashboard/src/domain/dashboard.ts` (research.md R9)
- [X] T012 [US1] In `dashboard/src/features/overview/OverviewPage.tsx` render the blockers as rows per data-model.md
  `Blocker.kind`, `Blocker.tone`, `Blocker.badge`, `Blocker.link`: gates (`OctagonAlertIcon`/`TriangleAlertIcon`,
  ID, tinted `StatusBadge` "blocks …", reason), failing pull requests (destructive "Failing" badge and link),
  collisions (warning, count, link to Work), the decisions row (counts of `proposed` ADRs, CRs and requirements,
  each linking to its register filtered on `proposed`, absent at zero); no coloured box; "nothing blocks" untinted
- [X] T013 [US1] Use the catalogue `Progress` (grey indicator) with the "n of m done" text for the epic and keep the
  current stage as the only primary badge in `dashboard/src/features/overview/OverviewPage.tsx`
- [X] T014 [P] [US1] Add the English and Polish texts (blocks, failing, decisions wait, collisions) to
  `dashboard/src/lib/text/en.ts` and `dashboard/src/lib/text/pl.ts`
- [X] T015 [US1] Extend the Overview tests in `dashboard/src/app/Overview.test.tsx`: each blocker's icon, badge tone and text,
  the decisions links and their filter, the absent row, the progress bar's value

**Checkpoint**: Overview complete and testable on its own

---

## Phase 4: User Story 2 – The registers show what waits and what is retired (P1)

**Goal**: tints only on proposed, needs-clarification and blocked; struck retired IDs; per-severity badges.

**Independent Test**: each register with the fixture in both modes (spec.md US2).

- [X] T016 [US2] In `dashboard/src/features/registers/RegisterPages.tsx` show the ID of a `superseded` or
  `deprecated` row as `text-muted-foreground line-through` with its status still in words (research.md R10)
- [X] T017 [US2] In `dashboard/src/features/registers/RegisterPages.tsx` add the Findings severity column: one
  `PriorityBadge` per present severity in order P0–P3 with "×n" (data-model.md `SeverityCounts.P0`–`SeverityCounts.P3`),
  "–" for `null` or absent, sorted by the highest severity (research.md R10)
- [X] T018 [P] [US2] Add the severity column's header and labels in English and Polish to
  `dashboard/src/lib/text/en.ts` and `dashboard/src/lib/text/pl.ts`
- [X] T019 [US2] Extend the register tests in `dashboard/src/app/App.test.tsx` ("Register status semantics"): tones of
  every status including `rejected` neutral, struck IDs, the severity badges, "–", the sort

**Checkpoint**: the registers complete and testable on their own

---

## Phase 5: User Story 4 – Products get the progress bar, the chart and the sparkline (P2)

**Goal**: the catalogue items by the procedure of `stacks/react/catalogue/README.md`. Placed before US3 because
Delivery's sparklines use the block.

**Independent Test**: the template smoke (spec.md US4).

- [X] T020 [US4] Copy the CLI's `progress.tsx` and `chart.tsx` from T001 into `stacks/react/catalogue/ui/`, run
  `stacks/react/catalogue/postprocess.py` (add a token mapping only if a literal needs one) and confirm
  `postprocess.py --check` is clean
- [X] T021 [US4] Write `stacks/react/catalogue/blocks/sparkline.tsx` and `sparkline.test.tsx` per
  contracts/catalogue-parts.md "`Sparkline` (block)": grey `--muted-foreground` line, gaps for `null`
  (`connectNulls={false}`), no axes/grid/tooltip/legend/dots, `isAnimationActive={false}`, `aria-hidden`, nothing
  with fewer than two values, `h-8 w-full`
- [X] T022 [US4] Add the `progress`, `chart` and `sparkline` entries to `stacks/react/catalogue/registry.json` with
  their files, dependencies and registry dependencies (contracts/catalogue-parts.md table) and descriptions an agent
  chooses by
- [X] T023 [US4] Show a progress bar and a sparkline (with a gap) in `stacks/react/template/src/app/CatalogueShowcase.tsx`
- [X] T024 [US4] Check that `dashboard/scripts/catalogue.mjs` (it copies every registry item) brings the three items into the
  dashboard and that the dashboard builds with them
- [ ] T025 [US4] Run the generator tests and the template smoke (quickstart.md 3); refresh the showcase baselines in
  the pinned container or note them for CI

**Checkpoint**: the catalogue items installed in a fresh product and in the dashboard

---

## Phase 6: User Story 3 – Delivery says whether each measure got better (P2)

**Goal**: change lines by declared direction, two sparklines, verdict badges.

**Independent Test**: Delivery with the fixture's better, worse, equal and missing cases (spec.md US3).

- [X] T026 [P] [US3] Write unit tests in `dashboard/src/domain/delivery.test.ts`: `compare` for every measure in
  `DIRECTIONS` with better, worse, same and each `none` reason (data-model.md `Comparison.kind`, `Comparison.reason`);
  shares in percentage points; `dailySeries` per 24-hour day ending at the window's end, with `null` gaps and the median rule of ADR-0097
- [X] T027 [US3] Add `DIRECTIONS`, `compare()` and `dailySeries(window, facts)` to `dashboard/src/domain/delivery.ts`
  (research.md R3, R11; data-model.md "Measure direction")
- [X] T028 [US3] In `dashboard/src/features/delivery/DeliveryPage.tsx` add the change line under each comparable
  tile (arrow by the sign, change, word, previous value; success/destructive by direction, no colour for no change),
  the reason line when there is none, no line on cost and deferred findings and on releases in the `release` window;
  leave T-90's window selector untouched
- [X] T029 [US3] Add the `Sparkline` to the merges and lead time tiles in
  `dashboard/src/features/delivery/DeliveryPage.tsx` from `dailySeries`
- [X] T030 [US3] Make the merged table's review column a `StatusBadge` (tone from `statusTone`, round number) in
  `dashboard/src/features/delivery/DeliveryPage.tsx` and the summary verdicts in
  `dashboard/src/features/delivery/ExecutionPage.tsx`
- [X] T031 [US3] Make Delivery a lazy route in `dashboard/src/app/routes.tsx` so recharts stays out of the first
  chunk (research.md R8; the execution card draws no chart, so it stays eager); check `dashboard/scripts/check-bundle.mjs` passes
- [X] T032 [P] [US3] Add the change words, reasons and verdict texts in English and Polish to
  `dashboard/src/lib/text/en.ts` and `dashboard/src/lib/text/pl.ts`
- [X] T033 [US3] Extend `dashboard/src/app/Delivery.test.tsx`: each tile's arrow, colour, word, previous value or
  reason; the sparklines hidden from screen readers; verdict badges on the table and the execution card

**Checkpoint**: Delivery complete

---

## Phase 7: User Story 5 – The Graph shows planned work as calm (P3)

**Goal**: verify T-99's ring tones and the legend; no code change expected (research.md R12).

**Independent Test**: the Graph around a planned item in both modes (spec.md US5).

- [X] T034 [US5] Check `dashboard/src/features/graph/marks.ts` and `Legend.tsx` against FR-015 (planned and draft
  neutral, grey type shapes, the warning entry's words in English and Polish); fix only a mismatch

---

## Phase 8: Polish and cross-cutting concerns

- [X] T035 Update the e2e states in `dashboard/e2e/*.spec.ts` (Overview blockers, registers, Delivery change lines and
  sparklines, the execution card, the Graph) and run axe in both modes
- [X] T036 Refresh the dashboard baselines: the pinned container runs emulated on this arm64 host and timed out
  under the machine's load, so the new and changed baselines come from CI with `npm --prefix dashboard run e2e:accept
  -- <run-id>` after the push (`docs/runbooks/visual-baselines.md`); the e2e states, their assertions and axe pass
  natively in light and dark
- [X] T037 [P] Write ADR-0115 (proposed, refines ADR-0097) in `docs/adr/` and its row in `docs/adr/README.md`
- [X] T038 [P] Update `docs/tech.md` (contract fields, Delivery comparisons, Overview blockers, registers, catalogue
  items and recharts) and `design/DESIGN.md` (chart component, sparkline)
- [X] T039 [P] Add the product-sync step (add `recharts` and `react-is` to `web/package.json`, `npm install`) to
  `docs/runbooks/product-sync.md` (FR-021)
- [X] T040 Set T-100's row in `docs/roadmap.md` to `done`
- [ ] T041 Run every check of quickstart.md and the AGENTS.md list that the change touches (dashboard, template smoke,
  generator, scripts, doc IDs, sources, spec artefacts, `factory_sync --check`)

---

## Dependencies and execution order

- Setup (T001–T002) → Foundational (T003–T009) → stories.
- US1 and US2 depend only on Foundational; US1 needs `Progress` from T020 (do T020 before T013).
- US4 (T020–T025) precedes US3's sparklines (T029); US3's comparisons (T026–T028) need only Foundational.
- US5 is independent.
- Polish runs after the stories; T036 after T035.

## Parallel examples

- Foundational: T007 beside T004–T005 (different files).
- US1: T010 and T014 beside each other; US2: T018 beside T016–T017; US3: T026 and T032 beside T027.
- Polish: T037, T038, T039 together.

## Implementation strategy

MVP is US1 on the foundational contract; then US2, US4, US3, US5 and polish, committing after each phase. One pull
request (`feat!: #643 …`), since the catalogue dependency is breaking for products (ADR-0074).
