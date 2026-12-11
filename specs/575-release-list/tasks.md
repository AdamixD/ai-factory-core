---

description: "Tasks of #575: every change since the latest release on Overview"
---

# Tasks: Every change since the latest release on Overview (#575)

**Input**: Design documents from `specs/575-release-list/`

**Prerequisites**: plan.md, spec.md, research.md, data-model.md, contracts/release.md, quickstart.md

**Tests**: Requested by the spec (Clarifications, "Tests and baselines"): contract tests, application
tests and one new end-to-end state.

**Organization**: Tasks are grouped by user story (US1: every change reachable in the table; US2: the
real count and the cut lines).

## Format: `[ID] [P?] [Story] Description`

- **[P]**: Can run in parallel (different files, no dependencies)
- **[Story]**: Which user story this task belongs to (US1, US2)

## Phase 1: Setup

**Purpose**: The application's dependencies, so its checks can run

- [X] T001 Install the dashboard's dependencies with `npm --prefix dashboard ci` (Node 26; copies the catalogue into the ignored `dashboard/src/components/`)

---

## Phase 2: Foundational (Blocking Prerequisites)

**Purpose**: `release.since_total` in the contract and the application's type; both stories read it

- [X] T002 Count every change the latest tag does not contain in `read_history` and write it as `release.since_total` (data-model.md `release.since_total`; also `0` in the early return when the integration branch does not resolve) in scripts/factory_dashboard.py
- [X] T003 [P] Add `since_total` to `release` in dashboard/dashboard.schema.json: required, `{"type": "integer", "minimum": 0}` (contracts/release.md; data-model.md `release.since_total`)
- [X] T004 [P] Add `since_total: number` to `Dashboard["release"]` in dashboard/src/domain/dashboard.ts
- [X] T005 Assert `release.since_total` in the existing release assertions (`test_offline_document_holds_the_repository_state` with the tag: 3; `test_no_roadmap_and_no_tag`: 3) and regenerate the fixture with `DASHBOARD_FIXTURE_UPDATE=1` (only `"since_total": 5` changes) in scripts/tests/test_factory_dashboard.py and dashboard/src/test/dashboard.fixture.json

**Checkpoint**: the contract and the application agree on `since_total`; every existing test passes.

---

## Phase 3: User Story 1 - See every change since the latest release (Priority: P1) 🎯 MVP

**Goal**: Overview's Release section shows every listed change in the data table (25 rows by default,
row count, page of pages, search, type filter, URL state on `/`).

**Independent Test**: a document with 59 changes since the tag → 25 rows, the total 59, page 2 from the
URL (`src/app/Overview.test.tsx`).

### Tests for User Story 1

- [X] T006 [P] [US1] Write the application tests in dashboard/src/app/Overview.test.tsx: 59 changes → the line "59 changes since", 25 rows and the row count 59 with the page of 3; `/?page=2` shows rows 26–50; the type filter from the URL (`type=["fix"]`) and a search for an issue number narrow the rows; a change without a type shows "No type" and "–" for its pull request; no change → "No change since the release." and no table
- [X] T007 [P] [US1] Add the end-to-end states "overview release paged" (59 changes, `/?page=2`), "overview release cut, filtered and searched" (1,000 of 1,234, the type filter and the search chosen in the toolbar) and "overview release without a tag" (100 of 140, "No type"), each `checkState` on the Release section as a region, with the changes from dashboard/src/test/changes.ts, in dashboard/e2e/overview.spec.ts

### Implementation for User Story 1

- [X] T008 [P] [US1] Create `overviewSearch = tableSearch({ filters: ["type"] })` with the comment naming routes.tsx in dashboard/src/features/overview/search.ts
- [X] T009 [US1] Give the `/` route `...routeSearch(overviewSearch)` in dashboard/src/app/routes.tsx (one import, one spread; nothing else in the shell)
- [X] T010 [P] [US1] Add the table texts to `overview` in dashboard/src/lib/text/en.ts and dashboard/src/lib/text/pl.ts: `changes` (table label), `search`, `columns` (`subject`, `type`, `pullRequest`, `date`), `noType`, `emptyTitle` and `emptyDescription` for the table's required empty state
- [X] T011 [US1] Replace the bare list in `Release` with `DataTable` mode `client` in dashboard/src/features/overview/OverviewPage.tsx: rows per data-model.md "Overview's release row" (`type` `-` for none), columns subject (strong, not hideable, wrapping), type (badge, `oneOf` filter, "No type" for `-`), pull request (mono `ExternalLink` to `githubUrl(dashboard, "pull", n)`, "–" without, not sortable), date (`dateColumn`); filter options: present types sorted, then "No type" when present; search text: the subject; remove `SINCE_SHOWN`

**Checkpoint**: US1 passes its tests; Overview shows every listed change.

---

## Phase 4: User Story 2 - The count is the real one (Priority: P1)

**Goal**: The document lists up to 1,000 changes with a tag and 100 without, the total is always true,
and Overview says when the list is cut.

**Independent Test**: the cap made small in a contract test → `since` cut, `since_total` true, with and
without a tag; Overview shows the cut lines.

### Tests for User Story 2

- [X] T012 [P] [US2] Add contract tests in scripts/tests/test_factory_dashboard.py: with a tag and `SINCE_LIMIT` patched to 2 → 2 listed, `since_total` 3, the newest first; without a tag and `SINCE_LIMIT_UNTAGGED` patched to 2 → 2 listed, `since_total` 3; the caps are 1,000 and 100; an integration branch that does not resolve gives `since: []` and `since_total: 0`; keep `test_truncated_lists` passing
- [X] T013 [P] [US2] Add the cut lines to dashboard/src/app/Overview.test.tsx: with a tag, 1,000 listed of 1,234 → "Newest 1,000 of 1,234 changes since"; without a tag, 100 of 140 → "No release yet." and "Newest 100 of 140 changes"; the Polish line of one of them

### Implementation for User Story 2

- [X] T014 [US2] Split the cap in scripts/factory_dashboard.py: `SINCE_LIMIT = 1000` (with a tag, the client-mode limit, UX-TABLE-05) and `SINCE_LIMIT_UNTAGGED = 100` (no tag), the comment citing spec 575; the loop appends while `len(since)` is below the cap of the case (data-model.md `release.since`)
- [X] T015 [P] [US2] Add `sinceCut(shown, total)` and `newestOf(shown, total)` to `overview` in dashboard/src/lib/text/en.ts and dashboard/src/lib/text/pl.ts (research.md R5)
- [X] T016 [US2] Choose the count line in `Release` from `since_total` and `since.length` and `latest` (every change listed → `since(total)`; cut with a tag → `sinceCut`; cut without → `newestOf`) in dashboard/src/features/overview/OverviewPage.tsx

**Checkpoint**: both stories pass; the count is true above the cap.

---

## Phase 5: Polish & Cross-Cutting Concerns

- [X] T017 [P] Describe `release.since_total` and both caps in the contract paragraph of docs/tech.md ("the newest `v*` tag and the changes of `develop` it does not contain")
- [X] T018 Run the checks of quickstart.md: the Python tests, `factory_dashboard.py --json --offline` on core, lint, typecheck, unit tests, build and e2e (axe) of the dashboard, `check_doc_ids.py`, `check_spec_artifacts.py`
- [ ] T019 Check the Overview screens by eye in the local dashboard (English and Polish, light and dark, page 2, a filter) and record in the hand-over that the baselines of `overview.spec.ts` come from CI with `npm run e2e:accept -- <run id>` after the first push (research.md R6)

---

## Dependencies & Execution Order

- Setup (T001) → Foundational (T002–T005) → US1 and US2 (independent of each other except that both
  edit `OverviewPage.tsx`, en.ts and pl.ts: do T011 before T016, T010 before T015) → Polish.
- Within US1: T008 → T009; T010 → T011; tests T006/T007 are written first and fail until T011.
- Within US2: T014 makes T012 pass; T015 → T016 makes T013 pass.

## Parallel Opportunities

- T003 and T004 beside T002.
- US1: T006, T007, T008 and T010 at once.
- US2: T012 (Python) beside T013 and T015 (TypeScript).
- T017 at any time after T014.

## Implementation Strategy

MVP is US1 on top of the foundation: every listed change becomes reachable, which is the visible
defect. US2 then makes the count true above 100 (the cap with a tag rises to 1,000) and words the cut.
Both ship in one pull request.
