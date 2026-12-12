---

description: "Task list for #687: Plan shows every open item by its live state, the horizon only a filter"
---

# Tasks: Plan shows every open item by its live state, the horizon only a filter

**Input**: Design documents from `/specs/687-plan-board-by-state/`

**Prerequisites**: plan.md, spec.md, research.md, data-model.md, contracts/dashboard-release.md

**Tests**: Requested by the plan (constitution VI): unit tests for the collector and the board, e2e with axe for the
pages.

**Organization**: Tasks are grouped by user story; each story is testable on its own.

## Format: `[ID] [P?] [Story] Description`

- **[P]**: Can run in parallel (different files, no dependencies)
- **[Story]**: Which user story this task belongs to (US1–US5 of spec.md)

## Phase 1: Setup

- [X] T001 Install the dashboard's dependencies (`npm --prefix dashboard ci`) and confirm the baseline checks pass on the branch: `npm --prefix dashboard test`, `python3 -m unittest discover -s scripts/tests -p 'test_factory_dashboard*.py'`

---

## Phase 2: Foundational (blocking prerequisites)

**Purpose**: The release data in the contract and the shared board helpers that every story reads.

- [X] T002 Add collector tests for `release.tags` (oldest first, UTC dates, `[]` without tags) and `merged[].released_in` (first tag by containment, `null` after the latest tag, a commit of a side line like `v0.3.x` gets the side tag) in scripts/tests/test_factory_dashboard.py, per data-model.md "Contract additions" (`release.tags[]`, `merged[].released_in`) and contracts/dashboard-release.md
- [X] T003 Compute `release.tags` (from `read_tags()`) and `merged[].released_in` (one `git rev-list <tag> --not <earlier tags>` per tag, research R1) in `read_history` of scripts/factory_dashboard.py; T002 passes
- [X] T004 Add `release.tags` and `merged[].released_in` to dashboard/dashboard.schema.json (required, additive in schema 2) and to the types `Release` and `Merged` in dashboard/src/domain/dashboard.ts (read a missing field as absent, contracts/dashboard-release.md)
- [X] T005 [P] Add `tags` and `released_in` to the fixture documents in dashboard/src/test/ and dashboard/e2e/scenario.ts, with merges before and after the latest tag (the regenerated fixture keeps its one tag, so Delivery's baselines do not move; the board's unit tests add tags of their own, and the collector tests a side tag)
- [X] T006 Create dashboard/src/domain/board.ts with `epicsOfRows` (research R3: the last epic row above in the same horizon block), the five columns `BOARD_COLUMNS` and `boardColumnOf` (data-model.md Card.column), `mergeOf` (research R2, R5: data-model.md Card.merge) and `cardsOf` building data-model.md Card (`kind`, `id`, `type`, `state`, `epic`, `horizon`, `waits`, `merge`, `order`); move `restate`'s block rule onto `epicsOfRows` in dashboard/src/domain/state.ts so both use one helper
- [X] T007 [P] Unit tests for `epicsOfRows`, `boardColumnOf`, `mergeOf` and `cardsOf` in dashboard/src/domain/board.test.ts (rows of three horizons, a rowless Bug with and without an epic, a live-done item without a merge)

**Checkpoint**: The contract carries the release data; the board's cards are computed and tested.

---

## Phase 3: User Story 1 – See every open item by its live state (Priority: P1) 🎯 MVP

**Goal**: Plan shows every open item in five columns by its computed state, whatever its horizon; deferred findings
hidden behind a count; no horizon toggle and no "Current epics" strip.

**Independent Test**: Plan on the fixture document with no filter shows a claimed item of Later under In progress, a
`ready` row and a signal-less rowless Bug under Defined, and the count of hidden deferred findings.

- [X] T008 [P] [US1] Tests in dashboard/src/domain/board.test.ts: `boardOf` returns no epic cards, every row not done of every horizon, rowless open Bugs and Tasks, none of `github.deferred` with their count (research R6), and the sort of data-model.md "Rules" (epic order, then row order, rowless issues after their epic's rows by number)
- [X] T009 [US1] Implement `boardOf(dashboard, search)` in dashboard/src/domain/board.ts (data-model.md "Rules"; the Done column is filled in US3 with the default period)
- [X] T010 [US1] Rewrite the board of dashboard/src/features/plan/PlanPage.tsx on `boardOf`: five columns with the column words To do, Defined, In progress, In review, Done; an epic label on each card (`No epic` for none); the hidden-findings line linking to `/findings`; remove the horizon toggle and the "Current epics" strip; keep the status line, the links and the execution link of spec 622
- [X] T011 [P] [US1] Texts for the columns, the epic label, "No epic" and the hidden findings in dashboard/src/lib/text/en.ts and dashboard/src/lib/text/pl.ts; drop the horizon toggle's and current epics' texts when unused
- [X] T012 [US1] Remove `currentEpics`, `issueCards`' horizon argument and `boardItems` from dashboard/src/domain/dashboard.ts when no reader is left, with their tests in dashboard/src/domain/dashboard.test.ts
- [X] T013 [US1] Update dashboard/e2e/plan.spec.ts and dashboard/e2e/live.spec.ts: the default view shows items of every horizon, a claimed Later item under In progress, the hidden-findings link; axe passes

**Checkpoint**: US1 works alone: the board shows work in progress whatever the horizon.

---

## Phase 4: User Story 2 – Narrow the board by epic, horizon and type (Priority: P1)

**Goal**: Filters epic, horizon and type in the URL.

**Independent Test**: `/plan?epic=E6` shows only E6's cards; reload keeps it; an unknown value falls back.

- [X] T014 [P] [US2] Tests for the filters in dashboard/src/domain/board.test.ts: epic (an epic, `none`), horizon (a rowless issue takes its epic's horizon), type, combined, empty means all (data-model.md "Board search" `epic`, `horizon`, `type`)
- [X] T015 [US2] The URL state in dashboard/src/features/plan/search.ts: `epic`, `horizon`, `type` per data-model.md "Board search" (`epic`, `horizon`, `type`), unknown values dropped (UX-FILTER-01); apply them in `boardOf`
- [X] T016 [US2] The filter controls in dashboard/src/features/plan/PlanPage.tsx (research R7): the catalogue's faceted filters for epic, horizon and type with their counts, a Reset while any filters, the filtered empty texts and `NoResults`, and their texts in dashboard/src/lib/text/en.ts and pl.ts
- [X] T017 [US2] e2e in dashboard/e2e/plan.spec.ts: `?epic=E…` shows only its cards, `?horizon=Next`, `?type=Bug`, reload keeps the filter, an unknown value falls back

---

## Phase 5: User Story 3 – Choose the period of the Done column (Priority: P2)

**Goal**: The Done column holds the merges of a chosen period, newest first.

**Independent Test**: On the fixture, the default shows merges after the latest tag; `?done=<earlier tag>` adds the
merges released in later tags; `?done=7` the last 7 days of `generated.at`.

- [X] T018 [P] [US3] Tests in dashboard/src/domain/board.test.ts for the period (research R4): `release` (`released_in` null), a tag, `7`, `30`, no tags (default `30`, no tag options), a live-done item counted as merged now, closed rowless Bugs and Tasks with a merge in the period, the newest-first sort (data-model.md "Board search" `done`; Card.merge)
- [X] T019 [US3] The period in dashboard/src/domain/board.ts and `done` in dashboard/src/features/plan/search.ts per data-model.md "Board search" `done`
- [X] T020 [US3] The period Select in the Done column's header in dashboard/src/features/plan/PlanPage.tsx, with its label and options (since the latest release naming it, each tag, 7 days, 30 days) and the texts in en.ts and pl.ts
- [X] T021 [US3] e2e in dashboard/e2e/plan.spec.ts: the default Done column, switching the period, the URL keeps it

---

## Phase 6: User Story 4 – See what waits for what on a card (Priority: P2)

**Goal**: "Waits for X (state)" with a dashed border while a predecessor is not done; no "After:" line.

**Independent Test**: A fixture row after a planned row shows "Waits for" and a dashed border; one after done rows
shows nothing.

- [X] T022 [P] [US4] Tests for `waits` in dashboard/src/domain/board.test.ts: not-done predecessors only, a `dropped` predecessor still blocks, an unknown ID ignored (research R8; data-model.md Card.waits)
- [X] T023 [US4] Render "Waits for" and the token class `border-dashed` on the card in dashboard/src/features/plan/PlanPage.tsx; remove the "After:" line; texts in en.ts and pl.ts
- [X] T024 [US4] e2e assertion in dashboard/e2e/plan.spec.ts for a waiting card

---

## Phase 7: User Story 5 – Overview shows the epics and their items (Priority: P2)

**Goal**: One panel replaces the Epic row, the stage progress and the Ready list.

**Independent Test**: Overview on the fixture lists the in-progress epics with progress; `?epics=done` lists done
epics; expanding one lists its items; "Open on Plan" opens `/plan?epic=…`.

- [X] T025 [P] [US5] Tests for `epicSummaries` in dashboard/src/domain/board.test.ts: groups of research R9, progress without dropped and deferred items, an epic without items (data-model.md "Epic summary" `group`, `items`, `progress`)
- [X] T026 [US5] Implement `epicSummaries` in dashboard/src/domain/board.ts and `epics` in dashboard/src/features/overview/search.ts (data-model.md "Epic summary"; default `in-progress`)
- [X] T027 [US5] Create dashboard/src/features/overview/EpicsPanel.tsx: the state toggle group, each epic with Progress and its numbers, a Collapsible list of its items with their states (done epics too), "Open on Plan" linking to `/plan?epic=<id>`, "No items" for an empty epic; texts in en.ts and pl.ts
- [X] T028 [US5] In dashboard/src/features/overview/OverviewPage.tsx replace the Epic row and the stage progress of `Stage` and the Ready list of `Next` with `EpicsPanel`; keep the stage, the gate and Done when; remove `currentEpic` and `stageProgress` from dashboard/src/domain/dashboard.ts when unused
- [X] T029 [US5] Update dashboard/e2e/overview.spec.ts: the panel's default, the filter in the URL, expanding a done epic, "Open on Plan"; axe passes

---

## Phase 8: Polish & cross-cutting

- [X] T030 [P] Update docs/tech.md: the contract's `release.tags` and `merged[].released_in`, Plan's board (columns, filters, period, hidden findings, waits for) and Overview's panel; cite FR-33, CR-033, ADR-0062, ADR-0117
- [X] T031 [P] Set US-59's row `done` in docs/roadmap.md (af-roadmap rule for the closing pull request)
- [X] T032 Run the checks of quickstart.md: lint, typecheck, unit tests, build, `check-bundle`, the collector tests, `check_doc_ids.py`, `check_roadmap.py`
- [X] T033 Render the visual baselines in the pinned container (`npm --prefix dashboard run e2e:update`, docs/runbooks/visual-baselines.md) and run `npm --prefix dashboard run e2e`; then stop the containers and remove `dashboard/node_modules`

---

## Dependencies & Execution Order

- Setup (T001) → Foundational (T002–T007) → US1 (T008–T013) → US2, US3, US4, US5 in any order (all read `boardOf` or
  `epicsOfRows` from Phase 2/3) → Polish.
- Within Foundational: T002 → T003; T004 → T005; T006 → T007.
- US2–US4 all edit PlanPage.tsx and board.ts, so they run one after another; US5 (Overview files) can run beside
  them.

## Parallel Examples

- Phase 2: T005 (fixtures) beside T006 (board.ts) once T004 is in.
- US5: T025–T029 beside US2–US4 (different files except en.ts and pl.ts, edited in separate hunks).
- Polish: T030 and T031 together.

## Implementation Strategy

MVP is US1: once Phase 3 passes, Plan already shows every open item by state, which fixes the reported defect. US2–US5
follow in the same pull request; the baselines are rendered once at the end (T033).
