---

description: "Tasks of #601: the cut-list notice only when GitHub actually cut a list"
---

# Tasks: The cut-list notice only when GitHub actually cut a list (#601)

**Input**: Design documents from `specs/601-cut-list-notice/`

**Prerequisites**: plan.md, spec.md, research.md, data-model.md, contracts/github-cut.md

**Tests**: requested by the spec (acceptance scenarios at, below and above each limit; SC-001–SC-003)
and by research R6.

**Organization**: Tasks are grouped by user story to enable independent implementation and testing of each story.

## Format: `[ID] [P?] [Story] Description`

- **[P]**: Can run in parallel (different files, no dependencies)
- **[Story]**: Which user story this task belongs to (US1, US2, US3)

## Phase 1: Setup (Shared Infrastructure)

**Purpose**: the test double the contract tests need

- [X] T001 Teach the `gh` stub in scripts/tests/test_factory_dashboard.py (`gh_stub`) to honour `--limit` on `pr list` and `issue list`, to answer `api --paginate repos/{owner}/{repo}/pulls/{n}/files --jq …` from a per-pull-request `all_files` list in the data (one filename per line), and to fail that call when the data says `files_fail`

---

## Phase 2: Foundational (Blocking Prerequisites)

**Purpose**: the contract field every story writes and every reader reads

- [X] T002 Add `github.cut` to the contract in scripts/factory_dashboard.py: `empty_github` gives `{"pull_requests": False, "issues": False, "files": []}` (data-model.md `github.cut.pull_requests`, `github.cut.issues`, `github.cut.files`); `shape_github` derives `truncated` from `cut` (data-model.md, rule 1) instead of setting it directly
- [X] T003 [P] Add `cut` to `$.properties.github` of dashboard/dashboard.schema.json as required, `additionalProperties: false`, per contracts/github-cut.md (data-model.md `github.cut.files`: integers ≥ 1, unique)
- [X] T004 [P] Add `cut: { pull_requests: boolean; issues: boolean; files: number[] }` to the `github` type in dashboard/src/domain/dashboard.ts and to dashboard/src/test/dashboard.fixture.json (all false, empty)

**Checkpoint**: the document validates against the schema with `cut`; no behaviour change yet beyond `truncated` being derived

---

## Phase 3: User Story 1 - No notice when nothing is cut (Priority: P1) 🎯 MVP

**Goal**: a list that only fills its limit is not marked as cut, in the snapshot and in the live layer

**Independent Test**: exactly 100 open pull requests, 200 open issues and a pull request with exactly 100 changed files give `truncated: false` and an empty `cut`; the live read of exactly 100 is not cut

### Tests for User Story 1

- [X] T005 [P] [US1] Replace `test_truncated_lists` in scripts/tests/test_factory_dashboard.py with tests at the limit (limits patched small): exactly `PR_LIMIT` pull requests, exactly `ISSUE_LIMIT` issues, a pull request whose `changedFiles` equals its listed files at `FILES_LIMIT` → `cut` empty, `truncated` false, no `api` files call in `calls.log`
- [X] T006 [P] [US1] Add to dashboard/src/api/live.test.ts: a list of exactly 100 open pull requests whose probe (`page=101`) returns `[]` → `overlay.truncated` false; the budget counts the probe only after a full page

### Implementation for User Story 1

- [X] T007 [US1] In `read_github` of scripts/factory_dashboard.py ask `gh pr list` for `--limit PR_LIMIT + 1` with the field `changedFiles`, and `gh issue list` (both calls, typed and untyped) for `--limit ISSUE_LIMIT + 1`
- [X] T008 [US1] In `shape_github` of scripts/factory_dashboard.py set `cut.pull_requests` when the raw list holds more than `PR_LIMIT` pull requests and shape only the first `PR_LIMIT` (by GitHub's order); set `cut.issues` when the raw issue list holds more than `ISSUE_LIMIT` and read bugs and deferred findings from the first `ISSUE_LIMIT` (data-model.md `github.cut.pull_requests`, `github.cut.issues`); remove the `>=` checks
- [X] T009 [US1] In `read` of dashboard/src/api/live.ts, when the list holds `PAGE` entries, request `pulls?state=open&per_page=1&page=${PAGE + 1}` once and set `truncated` only when it returns a pull request; add 1 to `needed` in `budget` when the last list was full (research R4)

**Checkpoint**: no false notice at the limits

---

## Phase 4: User Story 2 - A large pull request keeps all its files (Priority: P1)

**Goal**: an open pull request with more changed files than GitHub listed gets its whole file list

**Independent Test**: a pull request with `changedFiles` 116 and 100 listed files gets all 116 files and an empty `cut.files`; a failing read names it

### Tests for User Story 2

- [X] T010 [P] [US2] Add to scripts/tests/test_factory_dashboard.py: `changedFiles` 116 with 100 listed → 116 files, `cut.files` empty, collisions computed from all 116; the full read failing → `cut.files == [n]`, `truncated` true; `changedFiles` missing and 100 listed → the full read runs; at most 100 files with a matching count → no `api` call

### Implementation for User Story 2

- [X] T011 [US2] In `read_github` of scripts/factory_dashboard.py, for each pull request whose `changedFiles` exceeds its listed files, or whose `changedFiles` is missing and whose list reached `FILES_LIMIT`, read `gh api --paginate repos/{nameWithOwner}/pulls/{n}/files --jq '.[].filename'` and replace its `files` with those paths; on a failure or timeout keep the first list and set `filesUnread: true` (data-model.md, Raw read)
- [X] T012 [US2] In `shape_github` of scripts/factory_dashboard.py collect `cut.files`: the numbers of pull requests with `filesUnread`, or whose integer `changedFiles` exceeds their unique paths, ascending (data-model.md `github.cut.files`); extend `malformed` to accept `changedFiles` only as an integer or missing

**Checkpoint**: #596-like pull requests list every file

---

## Phase 5: User Story 3 - The notice says what was cut (Priority: P2)

**Goal**: one line per cut list, naming it, in English and Polish; the live overlay keeps what still applies

**Independent Test**: documents with each `cut` field set show the matching line; none set shows no notice

### Tests for User Story 3

- [X] T013 [P] [US3] Add to dashboard/src/api/live.test.ts: `applyOverlay` keeps `cut.issues`, keeps the `cut.files` numbers still open and drops closed ones, sets `cut.pull_requests` from the live read and derives `truncated` (data-model.md, Live overlay)
- [X] T014 [P] [US3] Add a view test of `GitHubNotice` (dashboard/src/lib/view.test.tsx, or the nearest existing test of `view.tsx`): no notice with an empty `cut`; the pull request line, the files line naming `#596`, and the issues line, in that order; Polish wording under the Polish locale

### Implementation for User Story 3

- [X] T015 [US3] In `applyOverlay` of dashboard/src/api/live.ts build `github.cut` from the overlay and the snapshot as in data-model.md (Live overlay) and derive `truncated`
- [X] T016 [P] [US3] Replace `github.truncated` in dashboard/src/lib/text/en.ts and dashboard/src/lib/text/pl.ts with three lines: `cutPullRequests(limit)`, `cutFiles(numbers)`, `cutIssues(limit)` (research R5)
- [X] T017 [US3] Render one `Alert` with one line per set field of `github.cut` in `GitHubNotice` of dashboard/src/lib/view.tsx, in the order pull requests, files, issues; no alert when nothing is set

**Checkpoint**: the notice names what was cut

---

## Phase 6: Polish & Cross-Cutting Concerns

- [X] T018 [P] Update docs/tech.md: the contract's `github` part (`cut`, `truncated` derived, limit + 1, the full file read) and the live layer's paragraph ("truncated at 100 like the snapshot" → cut only past 100, the probe)
- [X] T020 [US3] (review round 1, R1-1, R1-6) Add the end-to-end states "overview github cut" and "overview github cut in polish" to dashboard/e2e/overview.spec.ts and their baselines in dashboard/e2e/__screenshots__/overview.spec.ts/ (docs/runbooks/visual-baselines.md)
- [X] T021 (review round 1, R1-4) Check `OPEN_PULL_REQUESTS_SHOWN` and `OPEN_ISSUES_READ` against `PR_LIMIT` and `ISSUE_LIMIT` in dashboard/parity.rules.test.ts; the live layer's `PAGE` uses `OPEN_PULL_REQUESTS_SHOWN`
- [ ] T019 Run the checks of quickstart.md and AGENTS.md: the Python unit tests, `check_doc_ids.py --base origin/develop`, `check_spec_artifacts.py`, the dashboard lint, typecheck, tests and build

---

## Dependencies & Execution Order

- Setup (T001) → Foundational (T002–T004) → US1 (T005–T009) → US2 (T010–T012) → US3 (T013–T017) → Polish (T018–T019).
- US2 and US3 depend on the `cut` field of Phase 2; US3's files line needs US2's `cut.files` only for real data, not for its tests.
- Within a story, tests first, then implementation in the same file order.

## Parallel Example

```text
Phase 2: T003 (schema) and T004 (type, fixture) together, after T002.
US1: T005 (Python tests) and T006 (live tests) together.
US3: T013, T014 and T016 together; then T015 and T017.
```

## Implementation Strategy

MVP is US1: it removes the false notice the maintainer saw. US2 makes the file lists complete; US3
makes the notice say what was cut. All three ship in one pull request.
