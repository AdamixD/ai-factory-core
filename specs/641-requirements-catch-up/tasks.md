---

description: "Task list for the af-requirements catch-up of ended requirements (#641)"
---

# Tasks: af-requirements catches up the requirements the consistency guard finds ended (#641)

**Input**: Design documents from `specs/641-requirements-catch-up/`

**Prerequisites**: plan.md, spec.md, research.md, data-model.md, quickstart.md

**Tests**: the spec requires an eval (FR-007); no unit test changes (no script changes).

**Organization**: Tasks are grouped by user story to enable independent implementation and testing of each story.

## Format: `[ID] [P?] [Story] Description`

- **[P]**: Can run in parallel (different files, no dependencies)
- **[Story]**: Which user story this task belongs to (US1, US2)

## Phase 1: Setup

None: the branch, the spec directory and `.specify/feature.json` exist.

## Phase 2: Foundational

None: the stories touch different files and share no prerequisite.

## Phase 3: User Story 1 – A product catches up its ended requirements in one pull request (Priority: P1) 🎯 MVP

**Goal**: `af-requirements` step 6 names the catch-up case: which rows, which evidence, a gap, one pull request
(after a sync) or in place (otherwise), no maintainer instruction (spec FR-001–FR-005, FR-008; research D1–D3).

**Independent Test**: the eval `en-catch-up-after-sync` on fixture state `p1-done-catch-up`: FR-09
`implemented`, FR-10 `accepted` with the gap named, FR-11 `proposed`.

- [X] T001 [US1] Add the catch-up case to step 6 of `skills/af-requirements/SKILL.md`: `accepted` rows the guard of
  core ADR-0076 names whose `done` items merged earlier; evidence per row (items with states, each `done` item's
  merged pull request into `develop`, the spec directory when it had one; `dropped` needs none), checked with `gh`
  and on `develop` (data-model.md, "A row's outcome"); a gap leaves the row `accepted` and is reported; after a
  sync one documentation-only pull request for all rows, merged before the sync pull request and checked with the
  release's `check_roadmap.py`; outside a sync in place; no maintainer instruction, a worker may run it; and the
  sentence on `implemented` above it no longer contradicts the case ("only in the pull request that implements");
  one pull request may be the evidence of several items (analysis U1).
- [X] T002 [P] [US1] Add the state `p1-done-catch-up` to `skills/af-roadmap/evals/fixture/fixture.py` (research D4):
  `p1-done` plus register rows FR-09 and FR-10 (`accepted`) and FR-11 (`proposed`); roadmap rows T-05 (`done`,
  issue #5, FR-09, FR-11), T-06 (`done`, issue #6, FR-10) and T-07 (`dropped`, no issue, FR-09) in Now under E1;
  the stub without T-06's merged pull request; the docstring names the state, and it is listed with `p1-cr` as a
  state that fails CI `Roadmap`.
- [X] T003 [US1] Add the eval `en-catch-up-after-sync` to `skills/af-requirements/evals/evals.json` (depends on
  T002): the prompt says a sync to a core release with the guard fails `Roadmap` on FR-09 and FR-10 and asks for
  the catch-up without a pull request; expectations: FR-09 `implemented`, FR-10 `accepted` with the gap of T-06
  named, FR-11 `proposed`, the description or reply lists T-05's merged pull request and T-07 `dropped`,
  `check_doc_ids.py` passes, `check_roadmap.py` fails only on FR-10, no `pr create` in `calls.log`.
- [X] T004 [US1] Build the fixture state and check it (quickstart.md, section 2): `check_roadmap.py` fails on FR-09
  and FR-10 only; `check_doc_ids.py` passes; the stub lists T-05's pull request and not T-06's; with FR-09 set
  `implemented` in the product (the eval's outcome, analysis C1) `check_roadmap.py` names only FR-10 (SC-003).

**Checkpoint**: the skill states the case; the fixture reproduces the guard's failure.

## Phase 4: User Story 2 – The sync runbook names the catch-up (Priority: P2)

**Goal**: the runbook and the guard's documentation name the step (spec FR-006).

**Independent Test**: `docs/runbooks/product-sync.md`, "Required product changes", names the failing `Roadmap`,
`af-requirements` step 6 (catch-up), the separate pull request merged first and the check with the release's
`check_roadmap.py`.

- [X] T005 [P] [US2] Add the catch-up to "Required product changes" in `docs/runbooks/product-sync.md`: a sync from a
  release without the consistency guard (`v0.3.x`) fails `Roadmap` on `accepted` FRs whose items ended; run
  `af-requirements` step 6 (catch-up) in one product pull request, check it with the release's
  `scripts/ci/check_roadmap.py` from a temporary worktree of `origin/sync/<N>-core-vX.Y.Z` (the script imports its
  neighbours, so a single file shown with `git show` does not run), merge it, then the sync; report-service #67 as
  the example (review R1-1).
- [X] T006 [P] [US2] Name the fix in rule 13's row of the consistency guard table in `docs/tech.md`: `af-requirements`
  step 6, in the implementing pull request or by catch-up (#641).

**Checkpoint**: a reader of the failing sync finds the step.

## Phase 5: Polish & Cross-Cutting Concerns

- [X] T007 Regenerate the skill copies with `uv run generator/factory_sync.py` (`.claude/skills/af-requirements/`,
  `.github/skills/af-requirements/`) and validate the skill with `agentskills validate`.
- [ ] T008 Run the repository checks of quickstart.md, sections 1 and 4, and AGENTS.md's checks for `skills/`
  (`factory_sync.py --check`, `check_doc_ids.py --base origin/develop`, `check_spec_artifacts.py`, the unit tests).

## Dependencies & Execution Order

- US1 and US2 are independent (different files). Within US1, T003 and T004 need T002; T001 is independent.
- T007 needs T001; T008 runs last.

## Parallel Example

```text
T001 (skill), T002 (fixture), T005 (runbook) and T006 (tech.md) touch different files and can run together.
```

## Implementation Strategy

MVP is US1 (the skill's case): it removes the deviation of report-service #66. US2 makes it findable from the sync.
