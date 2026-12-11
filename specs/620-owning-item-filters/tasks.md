---

description: "Tasks of #620: owning item and epic on every issue and pull request, with filters"
---

# Tasks: Owning item and epic on every issue and pull request in the dashboard, with filters

**Input**: Design documents from `specs/620-owning-item-filters/`

**Prerequisites**: plan.md, spec.md, research.md, data-model.md, contracts/dashboard-issues.md

**Tests**: Requested by the issue (contract and app tests, the `ui` axis, new baselines), so each story has its
tests.

**Organization**: Tasks are grouped by user story (spec.md: US1 owner shown, US2 filters, US3 Plan, US4 live).

## Format: `[ID] [P?] [Story] Description`

- **[P]**: Can run in parallel (different files, no dependencies)
- **[Story]**: Which user story this task belongs to (US1–US4)

## Phase 1: Setup

- [X] T001 Confirm the baseline: run `python3 -m unittest scripts/tests/test_factory_dashboard.py` and `npm --prefix dashboard ci && npm --prefix dashboard test` on the branch before any change

---

## Phase 2: Foundational (the contract)

**Purpose**: `issues` in the document, schema and fixture; every story reads it.

- [X] T002 Read `parent` and `title` in `read_all_issues()` with the fallback chain of research.md R1 in `scripts/factory_dashboard.py`
- [X] T003 Add `issue_owners(items, open_issues, all_issues, numbers)` computing `Issue.number`, `Issue.title`, `Issue.type`, `Issue.parent`, `Issue.item` and `Issue.epic` (each a `Ref` with `Ref.id` and `Ref.issue`) by the rule of data-model.md (Issue, Ref, "Which issues are listed", "The owner rule") in `scripts/factory_dashboard.py`
- [X] T004 Add `issues` to `build()` from the open issues, the roadmap rows, the open pull requests and `merged[]` in `scripts/factory_dashboard.py`
- [X] T005 [P] Describe `issues`, `$defs.issue` and `$defs.ownerRef` (contracts/dashboard-issues.md) and require `issues` in `dashboard/dashboard.schema.json`
- [X] T006 Test the rule in `scripts/tests/test_factory_dashboard.py`: row, parent row (Bug under a story), rowless Bug under an epic row, epic without a row (`#N`), Epic itself, loop and unknown parent, a `gh` without `parent` (fallback), offline (roadmap item kept, epic null), the selection of listed issues
- [X] T007 Give the fixture scenario parents in `FIXTURE_GITHUB.all_issues` (#3 Epic of E3; #4, #5, #7, #20 under #3; #21 Bug under #4; #24 Bug under #40, an Epic without a row) in `scripts/tests/test_factory_dashboard.py` and regenerate `dashboard/src/test/dashboard.fixture.json`
- [X] T008 [P] Add `OwnerRef`, `Issue` and `Dashboard.issues` to `dashboard/src/domain/dashboard.ts`
- [X] T009 Add `ownerOf`, `refLabel`, `ownerValues` (row values), `knownOwnerValues` (data-model.md "App-side derived values") and `openPullRequestsOf(item)` with unit tests in `dashboard/src/domain/owner.ts` and `dashboard/src/domain/owner.test.ts`

**Checkpoint**: the document carries the owners; the contract test passes on the fixture.

---

## Phase 3: User Story 1 – See what each pull request belongs to (P1) 🎯 MVP

**Goal**: Work, Delivery's merged table and the execution card show the item and the epic with links.

**Independent Test**: the fixture's Work lists #31 with item `#7` and epic E3; Delivery's #14 shows `#24` and
`#40`; a pull request without an issue shows "–".

- [X] T010 [P] [US1] Add the labels (columns Item and Epic, link names, "–") in `dashboard/src/lib/text/en.ts` and `dashboard/src/lib/text/pl.ts`
- [X] T011 [US1] Add `RefLink` and `ownerColumns()` (two `textColumn`s with the `oneOf` filter, cells linking to the GitHub issue, existing tokens) in `dashboard/src/lib/owner.tsx`
- [X] T012 [US1] Replace Work's `item` column by the Item and Epic columns and extend its search text in `dashboard/src/features/work/WorkPage.tsx`
- [X] T013 [US1] Add the Item and Epic columns and search text to the merged table in `dashboard/src/features/delivery/DeliveryPage.tsx`
- [X] T014 [US1] Show the item and epic badges with links next to the number in `dashboard/src/features/delivery/ExecutionPage.tsx`
- [X] T015 [P] [US1] View tests: Work and Delivery cells and links, the execution card badges, "–" without an issue, in `dashboard/src/app/App.test.tsx` and `dashboard/src/app/Delivery.test.tsx`

---

## Phase 4: User Story 2 – Filter pull requests by epic and by item (P1)

**Goal**: faceted filters Item and Epic in the URL on Work and Delivery's merged table.

**Independent Test**: `/work?item=US-04` lists #30 and #33 only, after a reload too; `/work?epic=E3` lists the
E3 pull requests; `?item=US-06` shows the empty state with US-06 chosen.

- [X] T016 [US2] Accept a single value for `item` and `epic` (research.md R5) with a helper in `dashboard/src/lib/owner.tsx` and use it in `dashboard/src/features/work/search.ts` and `dashboard/src/features/delivery/search.ts`
- [X] T017 [US2] Add the filters Item and Epic (options from the rows with the known URL values) to Work in `dashboard/src/features/work/WorkPage.tsx`
- [X] T018 [US2] Add the filters Item and Epic to Delivery's merged table in `dashboard/src/features/delivery/DeliveryPage.tsx`
- [X] T019 [P] [US2] Tests: filter by epic (rowless Bug included), by item, single URL value, unknown value dropped, known value without rows, "–" excluded, in `dashboard/src/app/App.test.tsx` and `dashboard/src/app/Delivery.test.tsx`
- [X] T020 [US2] E2E with axe: Work filtered by epic, Work filtered by item kept after a reload, Delivery filtered by epic, in `dashboard/e2e/work.spec.ts` and `dashboard/e2e/delivery.spec.ts`

---

## Phase 5: User Story 3 – Jump from Plan to an item's open pull requests (P2)

**Goal**: "Open pull requests: n" on Plan's card linking to Work filtered by the item.

**Independent Test**: US-04's card shows "Open pull requests: 2" linking to `/work?item=["US-04"]`.

- [X] T021 [US3] Add the line and its link in `dashboard/src/features/plan/PlanPage.tsx` with its labels in `dashboard/src/lib/text/en.ts` and `dashboard/src/lib/text/pl.ts`
- [X] T022 [P] [US3] Test the count and the link (and no line for an item without open pull requests) in `dashboard/src/app/App.test.tsx`

---

## Phase 6: User Story 4 – Live pull requests keep their owner (P2)

**Goal**: a live pull request takes its owner from the snapshot's `issues`; an unlisted issue reads "–, next snapshot".

**Independent Test**: an overlay with a pull request of a listed issue and one of an unlisted issue.

- [X] T023 [US4] Show "–, next snapshot" in the Item and Epic cells for a pending owner and exclude it under an active filter in `dashboard/src/lib/owner.tsx`
- [X] T024 [P] [US4] Test the live cases in `dashboard/src/app/Live.test.tsx`

---

## Phase 7: Polish & Cross-Cutting

- [X] T025 Document `issues`, the owner rule and the reads in the dashboard contract paragraph of `docs/tech.md`
- [X] T026 Turn the roadmap row T-95 `done` in `docs/roadmap.md`
- [ ] T027 Retake the visual baselines in the pinned container (`npm --prefix dashboard run e2e:update`, `docs/runbooks/visual-baselines.md`) under `dashboard/e2e/__screenshots__/`
- [ ] T028 Run the checks of AGENTS.md (dashboard lint, typecheck, test, build, e2e; `scripts/tests`; `factory_sync --check`; doc IDs; spec artefacts; roadmap) and measure the size of core's document (quickstart.md step 5)

---

## Dependencies & Execution Order

- Phase 1 → Phase 2 (T002 → T003 → T004 → T006 → T007; T005 and T008 in parallel) → stories.
- US1 (T010–T015) before US2 (the filters use US1's columns); US3 and US4 need only Phase 2 and T011.
- Polish after the stories; T027 after every view change.

## Parallel Example

```text
T005 (schema) ‖ T008 (types) while T003 is written
T015 (US1 tests) ‖ T010 (texts)
T022 (US3 tests) ‖ T024 (US4 tests)
```

## Implementation Strategy

MVP: Phase 2 + US1 (owners shown). Then US2 (filters, the acceptance criteria of #620), US3, US4, and the polish
with baselines in one pull request.
