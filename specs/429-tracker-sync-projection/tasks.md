# Tasks: `tracker-sync` projection, modes `project` and `full`

**Input**: [spec.md](spec.md), [plan.md](plan.md)

Tests are requested (spec SC-001 to SC-005, plan "Tests"): each story's tests come first and fail
before its implementation.

## Phase 1: Setup

- [x] T001 `scripts/tracker_sync.py` `OPERATIONS` + `scripts/tests/fixtures/jira/swagger-v3.extract.json`: the ten operations of the plan, the extract rebuilt by `scripts/jira_openapi_pin.py --from` the upstream file (same sha256) (spec FR-016)
- [x] T002 [P] `scripts/tests/fake_github.py` and `scripts/tests/repo_builder.py`: the fake GitHub (issues, pulls, paging, token) and the temporary git repository builder (plan)

## Phase 2: Foundational

- [x] T003 `scripts/tests/fake_jira.py`: ticket store, workflow (transitions, resolution field, clearing), versions, user and issue properties, comments, remote links, the label search with `nextPageToken`, `break_at_write`, helpers; every answer still validated (spec FR-016)
- [x] T004 `scripts/tests/test_tracker_sync_contract.py`: each new operation once against the fake without violation; red before T003 serves them (spec FR-016, SC-005)
- [x] T005 `scripts/tracker_sync.py`: the shared `_request` retry loop, the `GitHub` and `Git` sources, the roadmap row parser, the mirrored closing pattern and branch types (spec FR-001)

## Phase 3: User Story 1 – one registered ticket per Ref (P1)

Independent test: a first `project` run creates one ticket per row and Bug issue; after an interruption at each write in turn, a further run creates no duplicate.

- [x] T006 [US1] `scripts/tests/test_tracker_sync_projection.py`: row parsing equal to `check_roadmap.py`, closing pattern equal, first run (type, label, summary, description, property in the creating call, remote link, register), second run writes nothing, interruption at each write, summary update without description change, a duplicate roadmap ID and a removed row (reported, no write), dry-run, register split, GitHub token missing, incomplete history; red before T007 (spec FR-001 to FR-005, FR-009, FR-014, SC-001, SC-002, SC-004)
- [x] T007 [US1] `scripts/tracker_sync.py`: `Register`, the ticket property, the label search and reconciliation, creation with the remote link, summary updates, the `project` loop, dry-run planning (spec FR-002 to FR-005, FR-009, FR-010, FR-014)

## Phase 4: User Story 2 – the computed state and Done (P1)

Independent test: the sample repository driven through every row state and issue outcome gives each ticket the state, resolution and fixVersion of the table.

- [x] T008 [US2] `scripts/tests/test_tracker_sync_projection.py`: the state table, the Epic rule, monotonic Done, Ready for Deployment and Done with fixVersion (`v0.1.0`, `0.1.0`, none), before the first tag, a hotfix, several pull requests, a revert, `dropped`, `not_planned`, `duplicate` with and without a resolution field (comment); red before T009 (spec FR-006 to FR-008, SC-003)
- [x] T009 [US2] `scripts/tracker_sync.py`: `compute`, the state move with the path search, resolutions and comments, fixVersion (spec FR-006 to FR-008)

## Phase 5: User Story 3 – corrections and the fuse (P2)

Independent test: a ticket moved by hand three times within 7 days of fake time is corrected twice, then left with an alarm; after 7 days it is corrected again.

- [x] T010 [US3] `scripts/tests/test_tracker_sync_projection.py`: manual Done corrected with one comment, the correction loop and the fuse, the reset, no path, a resolution left after leaving Done, a deleted ticket; red before T011 (spec FR-010, FR-011, SC-003)
- [x] T011 [US3] `scripts/tracker_sync.py`: `full` reading every registered ticket, correction detection, the fuse in the property, the alarms of a deleted ticket (spec FR-010, FR-011)

## Phase 6: User Story 4 – label ownership and uniqueness (P2)

Independent test: a removed label comes back with one comment; a changed `jira.label` replaces the old one; a foreign ticket raises an alarm and is not written.

- [x] T012 [US4] `scripts/tests/test_tracker_sync_projection.py`: restore with one comment, a second removal without a comment, label change, foreign ticket, intake candidates counted; red before T013 (spec FR-012, FR-013)
- [x] T013 [US4] `scripts/tracker_sync.py`: label restore and replacement, uniqueness alarm (spec FR-012, FR-013)

## Phase 7: User Story 5 – the run report (P3)

Independent test: a run with an alarm prints an error annotation, lists it in the summary and JSON report file, and exits 1; the workflow uploads the report.

- [x] T014 [US5] `scripts/tests/test_tracker_sync_projection.py` and `scripts/tests/test_tracker_sync_workflow.py`: report text, JSON, Markdown, `--report`, `::error` lines, exit codes, alarms carried by `project`; the Jira job's permissions, `fetch-depth: 0`, `GITHUB_TOKEN`, `--report`, upload step; red before T015 (spec FR-015, FR-017)
- [x] T015 [US5] `scripts/tracker_sync.py` report and `stacks/common/managed/tracker-sync.yml` (spec FR-015, FR-017)

## Phase 8: Polish

- [x] T016 `scripts/tests/test_tracker_sync.py`: replace the US-35 stub tests of `project` and `full`; module docstring and usage of `scripts/tracker_sync.py`
- [x] T017 [P] Docs: `docs/tech.md`, `docs/architecture.md`, `docs/structure.md`, `docs/runbooks/jira-overlay.md`
- [x] T018 Checks of `AGENTS.md` (unit tests, `factory_sync.py --check`, `check_must_coverage.py --list`, `check_sources.py`, `check_doc_ids.py`, `check_roadmap.py`, `check_env_files.py`, init + React template smoke)
- [x] T019 `docs/roadmap.md`: US-36 `done` with `#429` (its own commit at the end, af-pr)
