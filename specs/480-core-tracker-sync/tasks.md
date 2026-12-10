# Tasks: Turn on tracker-sync in core

**Input**: Design documents from `specs/480-core-tracker-sync/` (spec.md, plan.md)

**Tests**: the spec asks for them (FR-002, FR-003): the equality test and the narrowed guard.

## Phase 1: Setup

- [x] T001 Confirm roadmap IDs T-70 and T-71 with the coordinator (`python3 scripts/next_id.py --kind T`; confirmed 2026-12-10)

## Phase 2: User Story 1 – Core projects its work into AF (P1)

**Goal**: core has the bot's workflow, equal to the managed one.

**Independent Test**: `cmp stacks/common/managed/tracker-sync.yml .github/workflows/tracker-sync.yml`.

- [x] T002 [US1] Copy `stacks/common/managed/tracker-sync.yml` byte for byte to `.github/workflows/tracker-sync.yml`

## Phase 3: User Story 2 – Core's copy cannot drift (P1)

**Goal**: any byte of difference fails the unit tests, naming the managed file.

**Independent Test**: change one byte in a scratch copy; `python3 -m unittest scripts.tests.test_tracker_sync_workflow` fails.

- [x] T003 [US2] Replace the assertion "core gets no copy (spec 424)" with an equality test of core's copy against the managed file, whose message names the managed file as the source, in `scripts/tests/test_tracker_sync_workflow.py`

## Phase 4: User Story 3 – CI and the merge train still never call Jira (P2)

**Goal**: the guard skips core's copy by its exact path and nothing else.

**Independent Test**: the guard passes; it still lists `ci.yml`, `review.yml`, `dashboard.yml`, `product-sync.yml` and `oidc-interop.yml`.

- [x] T004 [US3] Exclude `.github/workflows/tracker-sync.yml` by path in `no_jira_files()` and assert that core's other workflows are still scanned and the copy is not, in `scripts/tests/test_tracker_sync_workflow.py`

## Phase 5: User Story 4 – The maintainer knows the steps around the merge (P2)

**Goal**: the runbook leads the maintainer through the merge of T-70 and into T-50.

**Independent Test**: read the section; its commands match the workflow's inputs and print no token.

- [x] T005 [US4] Rewrite "Core's own trial (T-50)" in `docs/runbooks/jira-overlay.md`: stages 2 and 3 arrive with T-70; before the merge the local `--mode full --dry-run` from the branch and the temporary required reviewer on the Environment `jira`; after it the approval of the first run, the removal of the rule, then T-50's `bootstrap` and scenarios; each step names who takes it, checked by `CoreTrialRunbook` in `scripts/tests/test_core_jira_profile.py` (the steps, the dispatch inputs against the workflow, no token printed)

## Phase 6: Polish & cross-cutting

- [x] T006 [P] Update the comment of `external-tracker` and `jira` in `.factory/factory.yaml` (stages, no key change)
- [x] T007 [P] Update the docstring of `scripts/tests/test_core_jira_profile.py` (stage 1 done; stages 2 and 3 through core's copy)
- [x] T008 [P] Update "Bot `tracker-sync`" in `docs/tech.md`: core runs the same workflow, kept equal by the test (spec 480)
- [x] T009 [P] Add `.github/workflows/tracker-sync.yml` with its source to `docs/structure.md`
- [x] T010 Roadmap in `docs/roadmap.md`: T-70 (#480, done), T-50 (#481, After + T-70, the maintainer's decisions of 2026-12-10 in Notes), T-71 in Later (planned, no issue)
- [x] T011 Run the checks of `AGENTS.md` that the change touches (unit tests, generator tests, `factory_sync.py --check`, must coverage `--list`, doc IDs, roadmap, sources, env files, spec artefacts, commits, breaking)

## Dependencies

T001 before T010. T002 before T003 and T004. T005–T009 are independent of each other. T011 last.

## Parallel example

T006, T007, T008 and T009 touch different files and can be done together after T002.

## Implementation strategy

US1 and US2 together are the minimum: the copy and its equality test. US3 must land in the same
commit, or the guard fails. US4 and the polish are docs.
