---

description: "Task list for keeping the people map out of public Actions logs (#673)"
---

# Tasks: tracker-sync keeps the people map out of public Actions logs (#673)

**Input**: Design documents from `specs/673-people-map-secret/`

**Prerequisites**: plan.md, spec.md, research.md, data-model.md, contracts/people-secret.md, quickstart.md

**Tests**: required by the spec (SC-001): the regression tests come first and are seen to fail.

**Organization**: Tasks are grouped by user story to enable independent implementation and testing of each story.

## Format: `[ID] [P?] [Story] Description`

- **[P]**: Can run in parallel (different files, no dependencies)
- **[Story]**: Which user story this task belongs to (US1, US2, US3)

## Phase 1: Setup

None: the branch, the spec directory and `.specify/feature.json` exist.

## Phase 2: Foundational

- [X] T001 Write the regression tests and record that they fail on the current code (red): in
  `scripts/tests/test_tracker_sync_workflow.py` job `jira` passes `JIRA_PEOPLE: ${{ secrets.JIRA_PEOPLE }}` and
  `JIRA_PEOPLE_VARIABLE: ${{ vars.JIRA_PEOPLE != '' }}`, and no managed or core workflow contains
  `vars.JIRA_PEOPLE` other than in that comparison (contracts/people-secret.md, "Workflow → bot"); in
  `scripts/tests/test_tracker_sync_people.py` the leftover warning in `bootstrap`, `project` and `full`
  (data-model.md Presence flag.`JIRA_PEOPLE_VARIABLE`, Leftover warning), the masks only in GitHub Actions, and
  the logins in `bootstrap`'s fact, each keeping the scan for no value outside the mask commands. Red on the
  code before the fix (2026-12-12, `python3 -m unittest discover -s scripts/tests -p '<file>'`): the workflow
  tests `test_jira_job_only_with_the_overlay` and `test_no_workflow_passes_the_people_variable_by_value` failed
  (2 failures, `.github/workflows/tracker-sync.yml:116` passed `vars.JIRA_PEOPLE`); the people tests failed 8 times –
  `test_a_leftover_variable_is_warned_in_every_mode_and_never_read` (project, full),
  `test_a_leftover_variable_without_the_secret_assigns_nobody`, `test_each_value_is_masked_first_in_github_actions`,
  `test_a_leftover_variable_is_a_warning_not_a_gap` (with and without a map), `test_a_resolvable_map_passes` and
  `test_the_fact_names_the_mapped_logins_never_a_value`

## Phase 3: User Story 1 – The people map never appears in a run's log (Priority: P1) 🎯 MVP

**Goal**: the workflow passes the secret, never the variable's value; the bot masks each value (spec FR-001,
FR-002, FR-004; research R1–R3).

**Independent Test**: the workflow tests of T001 pass; the mask test passes.

- [X] T002 [US1] Pass `JIRA_PEOPLE: ${{ secrets.JIRA_PEOPLE }}` and `JIRA_PEOPLE_VARIABLE: ${{ vars.JIRA_PEOPLE != '' }}`
  in job `jira` and rewrite the header comment (the secret, why, the presence flag) in
  `stacks/common/managed/tracker-sync.yml`; regenerate `.github/workflows/tracker-sync.yml` with
  `uv run generator/factory_sync.py`
- [X] T003 [US1] Register each value of a valid map as `::add-mask::` on stderr when `GITHUB_ACTIONS` is `true`,
  right after the map is read and before any other output, in `scripts/tracker_sync.py` (data-model.md People
  map.In a run; contracts/people-secret.md, "Bot output")

## Phase 4: User Story 2 – A leftover variable is reported, not used (Priority: P2)

**Goal**: a run with `JIRA_PEOPLE_VARIABLE=true` warns in every mode that reaches Jira (spec FR-003; research R2).

**Independent Test**: the leftover tests of T001 pass; without the flag no warning appears.

- [X] T004 [US2] Add the constant `PEOPLE_VARIABLE`, the warning text and its placement – the check `people`'s
  warnings in `bootstrap`, the report's warnings in `project` and `full` – in `scripts/tracker_sync.py`
  (data-model.md Presence flag.`JIRA_PEOPLE_VARIABLE`: only `true` counts; Leftover warning)

## Phase 5: User Story 3 – The runbook and the docs say secret (Priority: P2)

**Goal**: everything that instructs names the secret; the records carry the change (spec FR-005–FR-007;
research R4–R6).

**Independent Test**: `git grep -n "vars.JIRA_PEOPLE\|variable JIRA_PEOPLE\|variable \`JIRA_PEOPLE\`"` finds only
history (CR-029, ADR-0114, spec 624's spec, research, tasks and review), this spec and the leftover warning.

- [X] T005 [US3] Name the mapped logins in `bootstrap`'s fact of the check `people` in `scripts/tracker_sync.py`
  (contracts/people-secret.md, "Bot output")
- [X] T006 [P] [US3] Rewrite "People" and the roles table row of `docs/runbooks/jira-overlay.md`: `gh secret set
  JIRA_PEOPLE --env jira` typed by the maintainer in their own terminal, why a secret (public logs), keep the
  source outside the repository and set the whole map for a change, check with `bootstrap`, and the move from a
  variable (set the secret, delete the variable)
- [X] T007 [P] [US3] Update the people bullet and the workflow's Environment in `docs/tech.md`
- [X] T008 [P] [US3] Leave `specs/624-jira-assignee/` unchanged (immutable, constitution II; research R5): this
  spec and `specs/673-people-map-secret/contracts/people-secret.md` supersede its R8 and its contract's input
- [X] T009 [P] [US3] Add CR-031 (proposed) to `docs/requirements/changes.md`: FR-65's "Environment variable" and
  "WHILE the variable is unset" become the Environment secret
- [X] T010 [P] [US3] Write `docs/adr/ADR-0115-*.md` (proposed, refines ADR-0114) and its index row and ADR-0114's
  "Refined by" cell in `docs/adr/README.md`
- [X] T011 [P] [US3] Leave `CHANGELOG.md` to `scripts/release.py`: it has no [Unreleased] section and the next
  release-prep renders this fix from the commit `fix: #673 …` (cliff.toml: fix → Fixed); a hand-written
  `## [Unreleased]` would stay above every later version (`insert_section` puts a version above the first `## [`).
  The products' move goes in the pull request's description for the release notes' introduction

## Phase 6: Polish & Cross-Cutting Concerns

- [X] T012 Run the checks of AGENTS.md that the change touches (`factory_sync.py --check`, `check_doc_ids.py
  --base origin/develop`, `check_spec_artifacts.py`, `check_sources.py`, `check_env_files.py`, the `scripts/tests`
  and `generator/tests` suites) and the quickstart's step 1

## Dependencies & Execution Order

- T001 first (red), then T002–T005 (T003, T004 and T005 edit `scripts/tracker_sync.py` one after another).
- T006–T011 touch separate files and can run in parallel after T002 fixes the names.
- T012 last.

## Parallel Example

```text
T006 runbook | T007 docs/tech.md | T008 spec 624 | T009 CR-031 | T010 ADR-0115 | T011 release notes
```

## Implementation Strategy

US1 alone stops the leak (MVP); US2 keeps repositories that followed the old runbook from silently losing the
mirror; US3 keeps the next maintainer from repeating it. One pull request carries all three.
