---

description: "Task list for the delivery windows of 1 and 7 days"
---

# Tasks: Delivery windows of 1 and 7 days

**Input**: Design documents from `specs/577-delivery-windows/`

**Prerequisites**: plan.md, spec.md, research.md, data-model.md, contracts/windows.md, quickstart.md

**Tests**: Included: issue #577 names the tests and the fixture, and the `ui` axis needs new Delivery
baselines.

**Organization**: Tasks are grouped by user story (spec.md US1–US3).

## Format: `[ID] [P?] [Story] Description`

- **[P]**: Can run in parallel (different files, no dependencies)
- **[Story]**: Which user story this task belongs to (US1, US2, US3)

## Phase 1: Setup

- [ ] T001 Install the dashboard's dependencies and copy the catalogue (`npm --prefix dashboard ci`), and check that the base is green: `python3 -m unittest discover -s scripts/tests -p 'test_factory_dashboard.py'` and `npm --prefix dashboard test`

---

## Phase 2: Foundational (the contract)

**Purpose**: the window list every story reads.

- [ ] T002 Add `("1", 1)` and `("7", 7)` to `WINDOWS` between `release` and `30` in `scripts/factory_dashboard.py` (data-model.md `Delivery window.id` and `Delivery window.start`: `generated.at` − its days, exclusive, by the unchanged `delivery_window`; contracts/windows.md "Collector")
- [ ] T003 [P] Add `"1"` and `"7"` to `$defs.window.properties.id.enum` and set `$defs.delivery.properties.windows` `minItems`/`maxItems` to 5 in `dashboard/dashboard.schema.json` (data-model.md `Delivery window.id`, rules)
- [ ] T004 [P] Set `WINDOW_IDS = ["release", "1", "7", "30", "90"]` in `dashboard/src/domain/dashboard.ts` and update the comment of `windowOf` in `dashboard/src/domain/delivery.ts` ("all five")
- [ ] T005 Add windows `1` and `7` between `release` and `30` to `dashboard/src/test/dashboard.fixture.json`, computed from its fact records as research.md R6 says: `7` = #11 and #13 (merges 2, releases 0, lead time 7200 s n = 2, restore n = 0, change failure 0/0, review first pass 0 of 1 and rounds 2 over 1, cost n = 0 without 2); `1` = no merge (every count 0, every median `null` with n = 0, cost without 0)

**Checkpoint**: the document and the application know five windows.

---

## Phase 3: User Story 1 - The last day and the last week of delivery (Priority: P1) 🎯 MVP

**Goal**: "1 day" and "7 days" are offered in order, restorable from the URL, with every measure.

**Independent Test**: choose "7 days": the URL reads `window=7d` and the merges tile reads "2" with the lead time's n = 2; `?window=1d` opens "1 day"; `?window=bogus` opens the release window.

### Tests for User Story 1

- [ ] T006 [P] [US1] In `scripts/tests/test_factory_dashboard.py` `test_windows`: assert the ids `["release", "1", "7", "30", "90"]`, the 1-day and 7-day windows' start (`generated.at` − 1 and − 7 days), merges, releases, lead time and cost against the scenario, and a merge exactly at a window's start counted outside it (data-model.md `Delivery window.start`); replace the positional lookups (`found["windows"][0|1|2]`) in `test_offline_keeps_git_and_files`, `test_failing_runs_and_untyped_issues` and `test_no_release_tag` by lookups by id
- [ ] T007 [P] [US1] In `dashboard/src/app/Delivery.test.tsx`: the window choice offers the five labels in order; choosing "7 days" writes `window=7d`; `/delivery?window=1d` selects "1 day"; an unknown value selects "Since the latest release"
- [ ] T008 [P] [US1] In `dashboard/src/features/delivery/search.test.ts` (new, beside `search.ts`): `windowId` maps `1d` and `7d`, and the schema falls back to `release`

### Implementation for User Story 1

- [ ] T009 [US1] Extend `WINDOW_PARAMS` with `"1": "1d"`, `"7": "7d"`, the zod enum with `"1d"`, `"7d"`, and the comment in `dashboard/src/features/delivery/search.ts` (data-model.md "Window in the URL")
- [ ] T010 [P] [US1] Add the window labels `"1": "1 day"`, `"7": "7 days"` to `delivery.windows` and change `delivery.noRelease` to end "Choose a window in days." in `dashboard/src/lib/text/en.ts`
- [ ] T011 [P] [US1] Add `"1": "1 dzień"`, `"7": "7 dni"` and end `delivery.noRelease` with "Wybierz okno w dniach." in `dashboard/src/lib/text/pl.ts`
- [ ] T012 [US1] Update the header comment of `dashboard/src/features/delivery/DeliveryPage.tsx` to list the five windows (the toggle group already maps `WINDOW_IDS`)

**Checkpoint**: US1 works on desktop and in the unit tests.

---

## Phase 4: User Story 2 - Counts, not rates, in short windows (Priority: P1)

**Goal**: a window of at most 7 days shows counts only.

**Independent Test**: the 1-day window shows no "per week"; the 30-day window keeps it.

### Tests for User Story 2

- [ ] T013 [P] [US2] In `dashboard/src/domain/delivery.test.ts`: `perWeek(2, 86400)` and `perWeek(5, 604800)` are `null`, `perWeek(6, 2592000)` is 1.4 (data-model.md `Delivery window.seconds`, the long-window rule)
- [ ] T014 [P] [US2] In `dashboard/src/app/Delivery.test.tsx`: the 7-day window shows "2" merges and no text "per week"; a release window of 3 days (fixture edited in the test) shows no "per week"; the 90-day window keeps "0.1 per week"

### Implementation for User Story 2

- [ ] T015 [US2] In `dashboard/src/domain/delivery.ts` add `RATE_MIN_SECONDS = 7 * 86400` and return `null` from `perWeek` when `seconds <= RATE_MIN_SECONDS`, with a comment citing CR-030 (data-model.md `Delivery window.seconds`, the long-window rule; research.md R3)

**Checkpoint**: US1 and US2 pass their tests.

---

## Phase 5: User Story 3 - The window choice on a phone (Priority: P2)

**Goal**: below 640 px the window is chosen from a select; from 640 px the toggle buttons stay.

**Independent Test**: at 375 px the select is visible, the toggle group hidden, and the page has no sideways scroll.

### Implementation for User Story 3

- [ ] T016 [US3] In `dashboard/src/features/delivery/DeliveryPage.tsx`: give the `ToggleGroup` `className="hidden sm:flex"` and add beside it the catalogue `Select` (`@/components/ui/select`: `Select`, `SelectTrigger`, `SelectValue`, `SelectContent`, `SelectItem`) with `className="sm:hidden"` on its trigger, `aria-label={t.delivery.window}`, the same `selected` value, items from `WINDOW_IDS` labelled `t.delivery.windows[id]`, and the same change handler (`setSearch({ window: WINDOW_PARAMS[next], page: 1 })`) shared with the toggle group (research.md R4)

### Tests for User Story 3

- [ ] T017 [US3] In `dashboard/e2e/delivery.spec.ts`: a test at 375 × 812 (`test.use` in a `describe`, as `shell.spec.ts` does) that opens `/delivery`, finds the combobox "Window", chooses "7 days", checks `window=7d`, the merges tile without "per week", no sideways scroll (`scrollWidth - clientWidth <= 0`), and `checkState(page, "delivery on a phone")`
- [ ] T018 [US3] In `dashboard/e2e/delivery.spec.ts`: after "90 days", choose "7 days" and `checkState(page, "delivery in 7 days")`; replace the positional `const [release, month] = dashboard.delivery.windows` in "delivery without a release tag, and a window without a sample" by lookups by id (`release`, `30`)

**Checkpoint**: all stories pass; the e2e suite names the new states.

---

## Phase 6: Polish & Cross-Cutting Concerns

- [ ] T019 [P] In `docs/tech.md`: the contract paragraph ("`release` (… newest `v*` tag), `30` and `90` days") names `1`, `7`, `30` and `90`; the Delivery paragraph reads `window=release|1d|7d|30d|90d`, "rate per week for a window longer than 7 days" and the select below 640 px (spec 577, CR-030)
- [ ] T020 [P] Set T-90's roadmap row to `done` with its evidence (spec 577, CR-030 accepted 2026-12-11) in `docs/roadmap.md`
- [ ] T021 Regenerate the Delivery baselines in the pinned container (`npm --prefix dashboard run e2e:update`, `docs/runbooks/visual-baselines.md`) and review each changed PNG under `dashboard/e2e/__screenshots__/delivery.spec.ts/`; if Docker is unavailable, leave the baselines to CI's accept path and say so in the hand-over
- [ ] T022 Run the checks of `AGENTS.md` that the change touches: `uv run generator/factory_sync.py --check`, `python3 scripts/ci/check_doc_ids.py --base origin/develop`, `python3 -m unittest discover -s scripts/tests -p 'test_*.py'`, the dashboard line (`ci`, `lint`, `typecheck`, `test`, `build`), `npm --prefix dashboard run e2e`, `python3 scripts/ci/check_spec_artifacts.py --base origin/develop --head-branch "$(git branch --show-current)"`, `python3 scripts/ci/check_consistency.py`
- [ ] T023 Validate quickstart.md steps 1–4 by hand (`python3 scripts/factory_dashboard.py`, `/delivery` at 1280 px and below 640 px)

---

## Dependencies & Execution Order

- Setup (T001) → Foundational (T002–T005) → US1 (T006–T012) → US2 (T013–T015) → US3 (T016–T018) → Polish (T019–T023).
- US2 needs only T004 and T005 (the fixture's short windows); US3 needs T009–T011 (labels and URL values).
- T021 (baselines) after every UI change (T010–T016, T018).

### Parallel Opportunities

- T003 and T004 (different files) after T002; T006, T007 and T008 together; T010 and T011 together; T013 and T014 together; T019 and T020 together.

## Implementation Strategy

1. MVP: Phases 1–3 (the windows exist, are offered and restorable).
2. US2 removes the misleading rate; US3 fits the phone.
3. Polish: documentation, roadmap row, baselines, checks.
