# Tasks: The release builds the dashboard asset from the dashboard directory (#637)

**Input**: Design documents from `specs/637-release-npm-cwd/` (spec.md, plan.md, research.md, quickstart.md)

**Tests**: requested by the spec (FR-003): the fake npm and the publish test pin the working directory and the
arguments.

## Phase 1: Setup

- [X] T001 Confirm the baseline: `python3 -m unittest scripts/tests/test_release.py` passes on the branch before any change

## Phase 2: User Story 1 - The maintainer publishes a release with its dashboard asset (Priority: P1) 🎯 MVP

**Goal**: both npm steps of the dashboard build run in the temporary worktree's dashboard directory, without `--prefix`.

**Independent Test**: the publish test of `scripts/tests/test_release.py` reads the fake npm's log of working
directory and arguments; quickstart step 2 builds the real asset of `origin/main`.

### Tests for User Story 1

- [X] T002 [US1] Make `FAKE_NPM` in scripts/tests/test_release.py log `<cwd>\t<args>`, refuse `--prefix` (exit 1) and write `dist` into its working directory (research D3)
- [X] T003 [US1] Pin in the publish test of scripts/tests/test_release.py (spec 541 US1 class) that both calls ran with the exact arguments `ci --no-audit --no-fund` and `run build`, in the same `<temporary worktree>/dashboard` directory, not the maintainer's working tree; adapt the other readers of the npm log; run the suite and see it fail on the current code

### Implementation for User Story 1

- [X] T004 [US1] In `build_dashboard` of scripts/release.py run `npm *step` with `cwd=app` instead of `npm --prefix <app> *step`; change nothing else (research D1)
- [X] T005 [US1] Run `python3 -m unittest scripts/tests/test_release.py` and see it pass, the refusal tests included (spec FR-002)

## Phase 3: Polish & Cross-Cutting Concerns

- [X] T006 [P] Name the working directory of the two npm steps in the dashboard archive paragraph of docs/tech.md
- [X] T007 Real build per specs/637-release-npm-cwd/quickstart.md step 2: `build_dashboard` on `origin/main` (`5fd8b3ec`) into a temporary directory, no tag, no Release; record the archive's SHA-256 in the hand-over
- [X] T008 Run the checks of AGENTS.md the change touches (unit tests, `check_doc_ids.py --base origin/develop`, `check_sources.py`, `check_spec_artifacts.py`, `check_commits.py`, `factory_sync.py --check`, `check_env_files.py`)

## Dependencies & Execution Order

- T001 → T002 → T003 → T004 → T005 → T007 → T008; T006 any time after T001.
- One user story; no parallel story work.

## Parallel Example

```text
T006 (docs/tech.md) can run next to T002–T005 (scripts/).
```

## Implementation Strategy

MVP is the whole fix (User Story 1): it unblocks `release.py publish` for `v0.4.0`. Keep the change to the npm
calls, the fake npm, the test assertions and one docs sentence.
