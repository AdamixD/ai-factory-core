# Tasks: Greeting from an analysis (#509)

**Input**: `specs/509-greeting-from-analysis/` (spec, plan, research, data model, contract)

**Tests**: requested by the spec (FR-001 to FR-007, SC-002, SC-003): tests first within each story.

## Phase 1: Setup

- [x] T001 Extend the `gh` stub of `scripts/tests/test_factory_status.py` for `pr list --state open` with fields and `pr list --state all`, and add a helper that gives the test repository a local bare `origin`

## Phase 2: Foundational

- [x] T002 Move `SCHEMA` to 2 and add `sync` and `work` to `collect()` in `scripts/factory_status.py`, with `collect(offline, github=None, sync=None)` printing a `skipped` sync when none is given

## Phase 3: User Story 2 – a fresh `develop` (P1)

- [x] T003 [US2] Tests `Sync` in `scripts/tests/test_factory_status.py`: fast-forward of a clean `develop`, dirty tree, work branch, detached HEAD, `--offline`, no `origin`, unreachable remote, diverged and ahead `develop`, no `origin/develop`, and `collect()` without a sync
- [x] T004 [US2] Implement `sync()` in `scripts/factory_status.py` (fetch with prune, timeout, no prompt; fast-forward rules of research R2) and call it from `main()` only

## Phase 4: User Story 3 – work in progress (P1)

- [x] T005 [US3] Tests `WorkInProgress` in `scripts/tests/test_factory_status.py`: a second worktree with an uncommitted file, ahead and behind counts, open pull requests with checks and draft, the clean-up list from a merged pull request, nothing deleted, offline `null` with the reason
- [x] T006 [US3] Read the open and recent pull requests in `read_github` (one call replaced, one added; a `dict` subclass carries them unprinted) in `scripts/factory_status.py`
- [x] T007 [US3] Implement `read_work()` (worktrees, branches, pull requests, clean-up through `clean_merged.plan`) in `scripts/factory_status.py`

## Phase 5: User Story 4 – `--brief` (P2)

- [x] T008 [US4] Tests `Brief` in `scripts/tests/test_factory_status.py`: no stage or epic without their gates, the stage with `deferred-findings`, the epic with `not-in-roadmap`, sync and work lines
- [x] T009 [US4] Implement `--brief` and the `Sync:` line of the default text in `scripts/factory_status.py`

## Phase 6: User Story 1 – the greeting (P1)

- [x] T010 [US1] Rewrite step 4 of `skills/af-factory/SKILL.md`: the analysis, one to three recommendations with reasons (an alarm first), "add your own", several choosable; a concrete first message gets one line of state; stage and epic only when asked or when a gate on them is closed
- [x] T011 [US1] Document schema 2 (`sync`, `work`, `--brief`, the sync rules) in `skills/af-factory/references/status.md`
- [x] T012 [US1] Add the evals `pl-session-start-greeting` and `en-concrete-first-request` and adjust the expectations that require the stage or the epic in `skills/af-factory/evals/evals.json`; extend the eval `gh` stub only if a new call needs it

## Phase 7: User Story 5 – the interaction policy (P2)

- [x] T013 [US5] Write `policies/interaction/POLICY.md` (scope `org`, always on, version 0.1.0, GR-CHAT-001 to -004 and -006 as `SHOULD`)
- [x] T014 [US5] Run `uv run generator/factory_sync.py` and commit the generated rule, instruction and skill files

## Phase 8: Dashboard contract (after US-19 merges)

- [x] T015 Rebase on `develop` after US-19 (#237) merges, then accept status schema 2 in `dashboard/dashboard.schema.json`, `dashboard/src/domain/dashboard.ts` and the fixtures
- [x] T016 Run the dashboard checks (`lint`, `typecheck`, `test`, `build`) and the contract check

## Phase 8b: Review round 1 fixes

- [x] T021 Report `develop`'s CI result (`github.develop`) and make a red `develop` an alarm in `next` and `--brief` (spec FR-012), with tests in `scripts/tests/test_factory_status.py`

## Phase 9: Polish and docs

- [x] T017 Update `docs/tech.md` (repository state section: sync, work, `--brief`, schema 2; the dashboard contract line), `docs/structure.md` and `docs/architecture.md` where they say the state command never writes
- [x] T018 Update the "repository state" row of `docs/GLOSSARY.md` (schema 2, FR-60) without reordering
- [x] T019 Set US-45 `done` with its notes in `docs/roadmap.md`
- [ ] T020 Run the checks of `AGENTS.md` (unit tests, generator tests, `factory_sync --check`, MUST coverage, doc IDs, spec artefacts, breaking-change check)
