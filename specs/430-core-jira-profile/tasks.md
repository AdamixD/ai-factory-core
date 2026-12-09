# Tasks: Point core's profile at the Jira project AF for the trial

**Input**: Design documents from `specs/430-core-jira-profile/`
**Prerequisites**: plan.md, spec.md

## Format: `[ID] [P?] [Story] Description`

## Phase 1: Setup

- [x] T001 Confirm core has no tracker-sync workflow and no Jira reference in `.github/workflows/`, `scripts/ci/` or the merge train (`scripts/tests/test_tracker_sync_workflow.py` passes before the change)

## Phase 2: User Story 1 - Core's profile names its Jira project (P1)

- [x] T002 [US1] Write a failing test `scripts/tests/test_core_jira_profile.py`: the bot's reader (`profile_errors`, `tracker_sync.py --print-tracker --root <core>`) gives `jira` with site `https://af-site.atlassian.net`, project `AF`, label `af-core`; the generator's loader in `generator/tests/test_core_jira_profile.py`
- [x] T003 [US1] Add `external-tracker: jira` and the `jira:` block to `.factory/factory.yaml`; the test passes; `uv run generator/factory_sync.py --check` passes

## Phase 3: User Story 2 - Nothing calls Jira in core's CI or merge train (P1)

- [x] T004 [US2] In the same test, assert that the dry-run `bootstrap` without `JIRA_TOKEN` stops with exit 2 and a message naming the token, before any call; with a token, against the fake Jira shaped as `AF`, it reads the project and writes nothing (AC US3/1). That core has no tracker-sync workflow stays asserted by `scripts/tests/test_tracker_sync_workflow.py` (spec 424)

## Phase 4: User Story 3 - The maintainer runs the dry-run bootstrap against AF (P2)

- [x] T005 [P] [US3] Add the section "Core's own trial (T-50)" to `docs/runbooks/jira-overlay.md`: the stages, the local `bootstrap --dry-run` against `AF` with the token read outside the shell history, the exit codes, what to do with gaps; core has no workflow until stage 2
- [x] T006 [P] [US3] `docs/tech.md`, "Bot `tracker-sync`": core's profile turns the overlay on for the trial, core still has no workflow copy (stage 2 adds it)

## Phase 5: User Story 4 - The roadmap records the trial on core (P2)

- [x] T007 [US4] `docs/roadmap.md`: rewrite T-50 (ai-factory-core, `AF`, `af-core`, the three stages, after T-54 too) and add T-54 (#430, in-progress); touch no other row

## Phase 6: Polish

- [x] T008 Run the checks of `AGENTS.md` this change touches: `check_doc_ids`, `check_sources`, `check_roadmap`, `factory_sync --check`, the unit tests of `scripts/tests` and `generator/tests`, `check_spec_artifacts`, `check_commits`

## Dependencies & Execution Order

T001 → T002 → T003 → T004; T005, T006 and T007 after T003, in any order; T008 last.

## Notes

- No call to Jira from this session; no token is asked for or handled.
