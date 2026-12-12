---

description: "Task list for the tracker key on the dashboard (#621)"
---

# Tasks: The external tracker's ticket key next to items, issues and pull requests

**Input**: Design documents from `specs/621-tracker-key/`

**Prerequisites**: plan.md, spec.md, research.md, data-model.md, contracts/, quickstart.md; PR #659 (T-95) merged
into `develop` (it is: `1abce36e`)

**Tests**: Requested – the spec's Independent Tests and the quickstart name unit tests (Python, Vitest) and e2e
with axe; test tasks come before the code they cover within each story.

**Organization**: Tasks are grouped by user story. US4 (the report carries the map) is the data source of US1 and
US2, so it comes first although all four stories are P1.

## Format: `[ID] [P?] [Story] Description`

- **[P]**: Can run in parallel (different files, no dependencies)
- **[Story]**: Which user story this task belongs to (US1–US4 of spec.md)

## Phase 1: Setup

**Purpose**: Confirm the base the item builds on

- [X] T001 Check that `feat/621-tracker-key` contains T-95 (`dashboard/src/lib/owner-view.tsx`, `dashboard/src/domain/owner.ts` and `issues` in `dashboard/dashboard.schema.json` exist) and that `npm --prefix dashboard ci` and `python3 -m unittest discover -s scripts/tests -p 'test_*.py'` pass before any change

---

## Phase 2: Foundational (Blocking Prerequisites)

**Purpose**: The contract field every story reads or writes

- [X] T002 Add `tracker` to `dashboard/dashboard.schema.json` as a required top-level key, `null` or a `$defs/tracker` object with the fields and rules of data-model.md `tracker` (`tracker.kind`, `tracker.site`, `tracker.project`, `tracker.available`, `tracker.reason`, `tracker.run`, `tracker.tickets`) and a `$defs/ticket` (`key`, `state`)
- [X] T003 Add `"tracker": null` to `dashboard/src/test/dashboard.fixture.json` and every other fixture or test builder that writes a whole document (`dashboard/src/test/fixture.ts`, `dashboard/e2e/state.ts`, `scripts/tests/test_factory_dashboard.py` expectations of top-level keys), so the contract check stays green and existing baselines do not change
- [X] T004 Add the `Tracker` and `Ticket` types to `Dashboard` (`tracker: Tracker | null`) and the helpers `jiraUrl(tracker, key)` and `ticketOf(dashboard, label)` per data-model.md "Look-up in the app" in `dashboard/src/domain/dashboard.ts`, with tests in `dashboard/src/domain/dashboard.test.ts` (null tracker, unavailable tracker, unknown label, a known label)

**Checkpoint**: the contract describes `tracker`; the app compiles with `tracker: null`

---

## Phase 3: User Story 4 – The bot's report carries the key map (Priority: P1)

**Goal**: `tracker_sync.py` writes `tickets` into its JSON report of modes `project` and `full`

**Independent Test**: `python3 -m unittest scripts/tests/test_tracker_sync_projection.py -k tickets` – a project and a full report list every registered Ref with its key and state; bootstrap and error reports have no `tickets`

### Tests for User Story 4

- [X] T005 [US4] Add tests to `scripts/tests/test_tracker_sync_projection.py` (the projection harness of `test_tracker_sync`): a project run's report has `tickets` per data-model.md `tickets.<ref>`, `tickets.<ref>.key`, `tickets.<ref>.state` for rows, Bugs and intakes of the register including Refs the run did not examine; a full run likewise; a dry-run that would create a ticket leaves that Ref out; a bootstrap report and an error report have no `tickets`

### Implementation for User Story 4

- [X] T006 [US4] Add `tickets` to `Report` in `scripts/tracker_sync.py` (emitted by `as_json` only when set) and fill it after a project or full run from the whole register (`register.tickets`, entries with a key `k`, state `s` or null) per data-model.md "Ticket map" `tickets`, `tickets.<ref>`, `tickets.<ref>.key`, `tickets.<ref>.state`, never in bootstrap, error reports or notices, per contracts/report-tickets.md
- [X] T007 [US4] Add tests to `scripts/tests/test_tracker_read.py` and extend `read_report` in `scripts/tracker_read.py` to return, with `tickets=True`, `tickets` (the report's map or None) and `project` (the report's `target.project` or None) besides its existing keys, per contracts/report-tickets.md

**Checkpoint**: the bot's report carries the map; `read_report` passes it through

---

## Phase 4: User Story 1 – See each pull request's Jira ticket (Priority: P1) 🎯 MVP

**Goal**: The build writes the available map; Work, Delivery and the execution card show the key after each item and epic ID

**Independent Test**: build with the overlay on and a fake report holding tickets; `tracker.tickets` is keyed by label; the app's owner cells and badges show the key as a link to `<site>/browse/<KEY>`

### Tests for User Story 1

- [X] T008 [P] [US1] Add tests to `scripts/tests/test_factory_dashboard.py` for `read_tracker` with a fake runner: labels stripped of this repository's prefix (case-insensitive), other repositories' entries and malformed keys and labels dropped (data-model.md `tracker` validation), `run` taken from the report's run, `available` true and `reason` null; two builds within `DELIVERY_TTL` make one runner call (FR-009)
- [X] T009 [P] [US1] Add tests to `dashboard/src/app/Delivery.test.tsx` and `dashboard/src/app/App.test.tsx` (Work): with an available tracker, the Item and Epic cells show the key as a link named "Jira ticket <KEY>" to `<site>/browse/<KEY>`; an unregistered item shows its ID alone; the execution card's badges show the key

### Implementation for User Story 1

- [X] T010 [US1] Add `read_tracker(offline, github)` to `scripts/factory_dashboard.py`: `tracker_read.overlay` (the profile through `tracker_sync.read_target`) for site and project, `tracker_read.read_report` for the newest bot report, the label mapping and validation of data-model.md `tracker.tickets`, the `run` object of data-model.md `tracker.run`; call it from `build()` through `cached(("tracker", offline), …, DELIVERY_TTL)` and write `tracker` into the document
- [X] T011 [P] [US1] Add `owner.ticket(key)` ("Jira ticket <KEY>" / "Zgłoszenie Jira <KEY>") to `dashboard/src/lib/text/en.ts` and `dashboard/src/lib/text/pl.ts`
- [X] T012 [US1] Add `TicketLink` to `dashboard/src/lib/owner-view.tsx` (a muted mono `ExternalLink` to `jiraUrl`, named `t.owner.ticket(key)`, rendered only when `ticketOf` finds the label) and render it after `RefLink` in `OwnerCell` and after the ID inside each `OwnerBadges` badge

**Checkpoint**: with an available map every item and epic ref shows its key; nothing else on the pages changes

---

## Phase 5: User Story 2 – Know why keys are missing (Priority: P1)

**Goal**: An unavailable map gives a reason in the contract and one notice line on Work and Delivery

**Independent Test**: build with the overlay on and no readable report; `tracker.available` is false with the reason; Work and Delivery show "Jira keys: <reason>" and all their rows

### Tests for User Story 2

- [X] T013 [P] [US2] Add tests to `scripts/tests/test_factory_dashboard.py` for every unavailable case of FR-005: offline (no runner call), `tracker_read.Unread` (no run, no workflow), a download failure or a timeout, a report without `tickets` ("the latest report (mode M) has no tickets"), a report of another project ("the latest report is of project X, the profile names Y"), the build's GitHub source unavailable (GitHub's reason, no runner call), `gh` missing – each with `tickets` `{}` and the reason
- [X] T014 [P] [US2] Add tests to `dashboard/src/app/Delivery.test.tsx` and `dashboard/src/app/App.test.tsx`: an unavailable tracker shows one "Jira keys: <reason>" notice and every row; an available tracker with an empty map shows no notice

### Implementation for User Story 2

- [X] T015 [US2] Make `read_tracker` in `scripts/factory_dashboard.py` return `available: false` with the reasons of contracts/dashboard-tracker.md for each case of T013, catching `FileNotFoundError`, `subprocess.TimeoutExpired` and `tracker_read.Unread`, never raising out of `build()`
- [X] T026 [US2] Make `read_tracker` in `scripts/factory_dashboard.py` give, for a profile that names Jira but cannot be read, `available: false` with the profile's first error and "fix .factory/factory.yaml" instead of `tracker: null` (review R1-3), with a test in `scripts/tests/test_factory_dashboard.py`
- [X] T016 [P] [US2] Add `tracker.unavailable(reason)` ("Jira keys: <reason>" / "Klucze Jira: <reason>") to `dashboard/src/lib/text/en.ts` and `dashboard/src/lib/text/pl.ts`
- [X] T017 [US2] Add `TrackerNotice` to `dashboard/src/lib/owner-view.tsx` (an `Alert` in the style of `GitHubNotice` in `dashboard/src/lib/view.tsx`, shown only when `tracker` is set and not available) and render it with one line each in `dashboard/src/features/work/WorkPage.tsx` and `dashboard/src/features/delivery/DeliveryPage.tsx`

**Checkpoint**: every unavailable case is named on the page; the rows stay

---

## Phase 6: User Story 3 – No tracker, no change (Priority: P1)

**Goal**: Without the overlay the build reads nothing and writes `tracker: null`; the pages look as before

**Independent Test**: build with `external-tracker: none`; `tracker` is null and the fake runner records no `gh run` call; existing baselines pass unchanged

- [X] T018 [P] [US3] Add tests to `scripts/tests/test_factory_dashboard.py`: `external-tracker: none`, absent, or an invalid profile give `tracker: None` and no runner call
- [X] T019 [P] [US3] Add a test to `dashboard/src/app/App.test.tsx`: with `tracker: null` no key and no notice appear on Work and Delivery
- [X] T020 [US3] Make `read_tracker` in `scripts/factory_dashboard.py` return None before any `gh` call when `tracker_sync.read_target` gives no target

**Checkpoint**: products without Jira see `tracker: null` only

---

## Phase 7: Polish & Cross-Cutting Concerns

- [X] T021 [P] Add e2e cases to `dashboard/e2e/work.spec.ts` and `dashboard/e2e/delivery.spec.ts` (with an available tracker: keys on rows and on the execution card; with an unavailable tracker: the notice), with axe and new visual baselines only for the new cases (`docs/runbooks/visual-baselines.md`); existing baselines unchanged
- [X] T022 Write ADR-0116 (proposed; refines ADR-0062 and ADR-0078: the dashboard reads the Ref → key map from the bot's report artifact, never from Jira) with the `af-adr` skill in `docs/adr/` and its row in `docs/adr/README.md`
- [X] T023 [P] Add a line on `tracker` to the dashboard contract in `docs/tech.md` and on the report's `tickets` to `docs/runbooks/jira-overlay.md`, citing ADR-0116
- [X] T024 [P] Set T-96's row to `done` in `docs/roadmap.md`
- [X] T025 Run the quickstart and the checks of AGENTS.md: the Python suites, `uv run generator/factory_sync.py --check`, `python3 scripts/ci/check_doc_ids.py --base origin/develop`, `python3 scripts/ci/check_sources.py`, the dashboard's ci, lint, typecheck, test, build and e2e, `check_commits.py`, `check_spec_artifacts.py`

---

## Dependencies & Execution Order

- Setup (T001) → Foundational (T002–T004) → US4 (T005–T007) → US1 (T008–T012) → US2 (T013–T017) → US3 (T018–T020) → Polish (T021–T025).
- US1's build part (T010) needs US4's `read_report` (T007); its app part (T011, T012) needs only T004.
- US2 and US3 extend `read_tracker` of T010 and the owner view of T012: they follow US1 because they edit the same files.
- T021 needs T012 and T017; T022 precedes T023 (the line cites the ADR).

## Parallel Opportunities

- T008 and T009 (Python and app tests of US1); T011 beside T010.
- T013 and T014; T016 beside T015.
- T018 and T019.
- T023 and T024 after T022.

## Implementation Strategy

MVP is US4 plus US1: the bot writes the map and the pages show the keys. US2 and US3 make the missing and
the absent cases safe; all four ship in one pull request, since T-96 is one roadmap item.
