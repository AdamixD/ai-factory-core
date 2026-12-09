# Tasks: Profile keys for the external tracker

**Input**: [spec.md](spec.md), [plan.md](plan.md)

Tests are requested (spec SC-001, plan "Tests"): each story's tests come first and fail before its
implementation.

## Phase 1: Foundational

- [x] T001 `generator/factory/profile.py`: the constants and patterns of the plan, the `Jira` dataclass and the fields `tracker` (default `none`) and `jira` (default `None`) on `Profile` (spec FR-010)

## Phase 2: User Story 1 – a valid profile turns the overlay on (P1)

Independent test: a profile with `external-tracker: jira` and a valid block loads without an error and returns the values; without the keys the tracker is `none`.

- [x] T002 [US1] `generator/tests/test_profile_tracker.py`: the valid cases of User Story 1 (product, core, absent, explicit `none`, quoted values) assert no error and the `Profile.tracker` / `Profile.jira` values; red before T003 (spec FR-001, FR-008, FR-010)
- [x] T003 [US1] `generator/factory/profile.py`: `external_tracker(data, errors)` called from `load_profile` for every kind, filling `tracker` and `jira` (spec FR-001, FR-002, FR-008, FR-009)

## Phase 3: User Story 2 – a wrong configuration fails naming the key (P1)

Independent test: each invalid profile loads with exactly the expected error, which names its key.

- [x] T004 [US2] `generator/tests/test_profile_tracker.py`: every invalid case of User Story 2 and the edge cases (null tracker, null block, numeric project, trailing space, several errors in one block, 256-character label, `Profile.jira` is `None` on any block error); red before T005 (spec FR-001 to FR-007, SC-001)
- [x] T005 [US2] `generator/factory/profile.py`: the error branches of `external_tracker` and `label_error` in the plan's order, the site and project checks, unknown keys (spec FR-002 to FR-007)

## Phase 4: User Story 3 – a new product shows where to turn it on (P2)

Independent test: `factory init` writes the line and the commented example, and the profile loads without an error, also with the example uncommented.

- [x] T006 [US3] `generator/tests/test_profile_tracker.py` (class `TemplateProfile`, on the real template, rendered as `factory init` renders it; `test_init.py` runs on fixture templates): a new product's profile has `external-tracker: none` and the commented `jira:` example and loads cleanly; with the example uncommented and `external-tracker: jira` it loads cleanly too; red before T007 (spec FR-011)
- [x] T007 [US3] `stacks/common/template/.factory/factory.yaml`: the lines of the plan (spec FR-011)

## Phase 5: Polish

- [x] T008 [P] `docs/tech.md`, section "Generator `factory sync` v0": the bullet **External tracker** (spec FR-013)
- [x] T009 The checks of `AGENTS.md`: generator and script unit tests, `factory_sync.py --check`, check_must_coverage, the init smoke and the React template smoke (the FastAPI smoke is not needed: no file under `stacks/fastapi/` or a check it uses changes) (spec SC-002, SC-003); no network use in the new code (spec FR-012, SC-004)
- [x] T010 `docs/roadmap.md`: US-34 `done`, in a commit of its own (af-pr step 4)
- [ ] T011 The review round (`af-code-review`)

## Dependencies

T001 → T002 → T003 → T004 → T005; T006 → T007 (independent of T002–T005, needs T003 for the clean load); T008 any time; T009 after T007; T010 and T011 last.
