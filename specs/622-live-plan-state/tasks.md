---

description: "Tasks of #622: Plan shows the live state of each item, with the tracker's rule"
---

# Tasks: Plan shows the live state of each item, with the tracker's rule

**Input**: Design documents from `specs/622-live-plan-state/`

**Prerequisites**: plan.md, spec.md, research.md, data-model.md, contracts/dashboard-states.md, quickstart.md

**Tests**: Requested by the spec (FR-002, FR-010, SC-001, SC-004: the bot's tests unchanged, shared fixtures for
the bot, the collector and the port; new Plan baselines), so each story has its tests.

**Organization**: Tasks are grouped by user story (spec.md: US1 live states of rows, US2 rowless Bugs and Tasks,
US3 Jira and Plan agree, US4 the live layer, US5 the local session).

## Format: `[ID] [P?] [Story] Description`

- **[P]**: Can run in parallel (different files, no dependencies)
- **[Story]**: Which user story this task belongs to (US1–US5)

## Phase 1: Setup

- [X] T001 Confirm the baseline on the rebased branch: `python3 -m unittest discover -s scripts/tests -p 'test_*.py'` and `npm --prefix dashboard ci && npm --prefix dashboard test`

---

## Phase 2: Foundational (the shared rule and the contract)

**Purpose**: The one rule module, the bot using it unchanged, and the contract fields every story reads.

- [X] T002 Create `scripts/item_state.py` (standard library only): the mirrors `ITEM_ID`, `CLOSING`, `BRANCH_TYPES`, `WORK_BRANCH`, `INTAKE`; the frozen dataclass of data-model.md `Phase.name`, `Phase.resolution`, `Phase.reason`, `Phase.version`; `claimed`, `assignees`; `Facts.of`, `Facts.issue`, `Facts.row`, `Facts.shipped` (rule steps 1–3 of data-model.md "The rule, in order"); `epic_rollup` (step 5); `board(phase, default)` (data-model.md "Board word")
- [X] T003 Make `tracker_sync.compute` build its `Desired` states from `item_state` phases (null → `ROW_STATES[row.state]`, To Do for a Bug), re-export the mirrors and `claimed`, and reword the "self-contained" comment in `scripts/tracker_sync.py`; the tracker-sync tests pass unchanged (FR-002)
- [X] T004 [P] Add `scripts/item_state.py` to `managed:` beside `scripts/tracker_sync.py` in `stacks/common/stack.yaml`
- [X] T005 [P] Describe `item.row_state`, `issue.state`, `issue.signals`, `$defs.signals` and `pullRequest.closes` (contracts/dashboard-states.md) in `dashboard/dashboard.schema.json`
- [X] T006 [P] Add `Item.row_state`, `Issue.state`, `Issue.signals` (data-model.md Signals: `claim`, `branch`, `pull_requests`, `stale_claim`, `session`) and `PullRequest.closes` to `dashboard/src/domain/dashboard.ts`; `BOARD` and `boardColumn` gain `in-review`
- [X] T007 Create `dashboard/src/domain/state.ts`, the port of the rule (`facts`, `ofIssue`, `ofRow`, `epicRollup`, `boardState`; `released` false) of contracts/dashboard-states.md

**Checkpoint**: the bot's tests pass; the rule exists in Python and TypeScript.

---

## Phase 3: User Story 1 – See the real state of each roadmap item (P1) 🎯 MVP

**Goal**: Plan puts every row in the column of its computed state, with one status line.

**Independent Test**: the fixture's `planned` row whose issue is assigned sits in In progress with "claimed @…"; a row with an open pull request sits in In review; a stale claim has the
tinted badge "claim stale".

- [X] T008 [US1] Read `assignees,labels` in the open-issue read, and `state,stateReason,assignees,labels` in the first attempt of `read_all_issues()` (research.md R4) in `scripts/factory_dashboard.py`
- [X] T009 [US1] Add `closes` to `github.pull_requests[]` (data-model.md `pullRequest.closes`) and read the work branches from `git for-each-ref refs/heads refs/remotes/origin` in `scripts/factory_dashboard.py`
- [X] T010 [US1] Compute `items[].state` (data-model.md `Item.state`) and `items[].row_state` (`Item.row_state`), each issue's `state` and `signals` (data-model.md `Issue.state`, Signals `claim`, `branch`, `pull_requests`, `stale_claim`) with `item_state` in `build()` of `scripts/factory_dashboard.py`; without GitHub the rule runs over what is known (edge case "No GitHub")
- [X] T011 [US1] Contract tests in `scripts/tests/test_factory_dashboard.py`: a claim → in-progress; an open pull request (draft too, or body-linked by `closes`) → in-review; a branch only → in-progress; a closed issue not planned → dropped; a done row with an open issue → in-progress; an intake assignee is no claim; a stale-claim warning → `stale_claim`; offline → the row's state; `build()` makes the same `gh` calls as before (FR-012)
- [X] T012 [US1] Give the fixture scenario assignees, a work branch and a closing keyword (the stale claim is set on a fixture copy in the view and e2e tests: the scenario's consistency check cannot be stubbed without changing every baseline) in `scripts/tests/test_factory_dashboard.py` and regenerate `dashboard/src/test/dashboard.fixture.json` (`DASHBOARD_FIXTURE_UPDATE=1`)
- [X] T013 [P] [US1] Add the column, status-line and stale-claim texts in `dashboard/src/lib/text/en.ts` and `dashboard/src/lib/text/pl.ts`
- [X] T014 [US1] Plan's board in `dashboard/src/features/plan/PlanPage.tsx`: five columns with a status badge and a count pill in each header, the card's status line (FR-006: a status badge with the reason first, the details after, the catalogue's Spinner while checks are pending but never under reduced motion; the UX lint forbids pulse classes), the tinted "claim stale" badge (review round 1 replaced the dots and the card tint)
- [X] T015 [US1] Current epics (FR-008): every epic whose `state` is in-progress, in roadmap order, else the first Now epic, in `dashboard/src/domain/dashboard.ts` and `dashboard/src/features/plan/PlanPage.tsx`
- [X] T016 [P] [US1] Unit and view tests: `boardColumn` with `in-review`, `currentEpics`, the status line of each case, the tint, in `dashboard/src/domain/dashboard.test.ts` and `dashboard/src/app/App.test.tsx`

---

## Phase 4: User Story 2 – Bugs and Tasks without a row appear (P1)

**Goal**: Every open rowless Bug or Task gets a card in its epic's horizon.

**Independent Test**: the fixture's rowless Bug under E3 appears in E3's horizon as `#<n>`; a rowless Task without
an epic appears in Now; closed, intake and Epic issues have no card.

- [X] T017 [US2] Add `issueCards(doc)` (data-model.md "Plan cards": Bug or Task, no row, open state, horizon of `epic.id`'s row or Now) to `dashboard/src/domain/dashboard.ts`
- [X] T018 [US2] Render the issue cards (`#<n>`, title, type badge, status line) in the board of their horizon in `dashboard/src/features/plan/PlanPage.tsx`
- [X] T019 [P] [US2] Tests: the horizon rule, the Bug sub-issue of a story has its own card, closed/intake/Epic excluded, in `dashboard/src/domain/dashboard.test.ts` and `dashboard/src/app/App.test.tsx`

---

## Phase 5: User Story 3 – Jira and Plan agree (P1)

**Goal**: The bot, the collector and the port give the same columns over shared fixtures.

**Independent Test**: `python3 -m unittest scripts/tests/test_item_state.py` and `npm --prefix dashboard test -- state` pass.

- [X] T020 [US3] Write the shared cases (rows, issues, pulls, branches, tags, `on_main`, `expected: {ref: {jira, board}}`, research.md R7) covering every step of the rule in `dashboard/src/test/item-state.cases.json`
- [X] T021 [US3] `scripts/tests/test_item_state.py`: over each case run `tracker_sync.compute` (fake `Git`) and the collector's computation; check `expected.jira`, `expected.board` and the column agreement of every row and Bug (FR-010, SC-001)
- [X] T022 [P] [US3] `dashboard/src/domain/state.test.ts`: the port over the same cases gives `expected.board`

---

## Phase 6: User Story 4 – The published dashboard re-reads claims and pull requests (P2)

**Goal**: Refresh reads the open issues once more and recomputes the states with the port.

**Independent Test**: a live answer assigning a `ready` row's issue moves it to In progress; an open issue missing
from an uncut live list moves to Done; the budget counts one more request.

- [X] T023 [US4] `GitHubPublicSource.read` adds `GET /repos/{r}/issues?state=open&per_page=100` (ETag, pull requests dropped, a full page is cut), `Overlay.issues` (data-model.md "Live overlay") and `budget().needed` + 1 in `dashboard/src/api/live.ts`
- [X] T024 [US4] `applyOverlay` recomputes `items[].state`, `issues[].state` and `issues[].signals.{claim, pull_requests}` with `state.ts` from the snapshot facts, the live pull requests (branch ∪ `closes` from the body) and the live claims in `dashboard/src/api/live.ts`
- [X] T025 [P] [US4] `PARTS` gains `issues` in `dashboard/src/api/dashboard.ts`; Plan's panel lists the parts it reads in `dashboard/src/features/plan/PlanPage.tsx`
- [X] T026 [P] [US4] Tests: the extra request and its budget, the cut page, the claim and pull request recomputation, the closed-by-absence rule, in `dashboard/src/api/live.test.ts`

---

## Phase 7: User Story 5 – Locally, a running worker says so (P3)

**Goal**: The local dashboard marks an issue whose worktree brief has no report.

**Independent Test**: a temporary worktree with `af-brief.md` naming `#N` and no `af-report.md` gives
`signals.session == "running"` locally and never in a snapshot.

- [X] T027 [US5] Read the sessions (research.md R5: `git worktree list --porcelain`, the git dir, `af-brief.md` without `af-report.md`, the brief heading's issue) only in `mode == "local"`, into data-model.md Signals `session`, in `scripts/factory_dashboard.py`
- [X] T028 [P] [US5] Tests: brief without report → running; with report → null; heading without an issue → null; snapshot mode → null, in `scripts/tests/test_factory_dashboard.py`
- [X] T029 [US5] Show "session running" with the catalogue's Spinner first in the status line (the UX lint forbids pulse classes in product code) in `dashboard/src/features/plan/PlanPage.tsx`

---

## Phase 8: Polish & Cross-Cutting Concerns

- [X] T030 [P] Write ADR-0117 (proposed; one state rule for the tracker and the dashboard; refines ADR-0062, ADR-0097, ADR-0109) in `docs/adr/ADR-0117-one-item-state-rule.md` and its row in `docs/adr/README.md`
- [X] T031 [P] Add CR-031 (proposed; on FR-33 and FR-54) in `docs/requirements/changes.md`
- [X] T032 [P] Describe the rule module, the contract fields and the live read in `docs/tech.md` and `docs/architecture.md`
- [X] T033 [P] Set US-55's row to `done` in `docs/roadmap.md`
- [X] T034 e2e scenarios (In review column, status line, stale tint, rowless Bug card, live claim) and new Plan baselines in `dashboard/e2e/plan.spec.ts` and `dashboard/e2e/live.spec.ts`; run the whole e2e suite and the view tests, and renew the Overview and Graph expectations and baselines that change only because the fixture's computed states change (no code change in T-100's files)
- [X] T035 Run the AGENTS.md checks (unittest, generator tests, dashboard lint/typecheck/test/build, e2e, `check_doc_ids`, `factory_sync --check`, `check_must_coverage --list`, `check_spec_artifacts`) and the quickstart scenarios – ran 2026-12-12 on the branch: unit tests (scripts, generator, rulesets), dashboard lint, typecheck, tests, build and the whole e2e suite natively, the react template smoke, `check_doc_ids`, `factory_sync --check`, `check_must_coverage`, `check_spec_artifacts`, `check_commits`, `check_sources`, `check_env_files` and the shell tests pass; `check_consistency` reports only what the merge and the maintainer settle (#622 open while US-55 is done; ADR-0117 and CR-031 proposed)

---

## Dependencies & Execution Order

- Setup → Foundational (T002 → T003; T005, T006 parallel; T007 after T006) → stories.
- US1 needs T002–T007. US2 needs T010 (issue states) and T006. US3 needs T002, T003, T007 and T010.
  US4 needs T007 and T009 (`closes`). US5 needs T010.
- Polish after the stories; T034 needs US1, US2 and US4.

## Parallel Example: Foundational

```text
T004 stacks/common/stack.yaml
T005 dashboard/dashboard.schema.json
T006 dashboard/src/domain/dashboard.ts
```

## Implementation Strategy

1. MVP: Foundational + US1 (rows in their live columns, the bot unchanged).
2. US2 and US3 next (P1): the rowless cards and the agreement test.
3. US4 (the live layer), then US5 (local session).
4. Polish: records, docs, e2e and baselines, checks.
