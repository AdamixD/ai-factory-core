# Feature Specification: `af-roadmap` puts a planning pull request on a Task issue (#442)

**Feature Branch**: `feat/442-roadmap-task-branch`

**Created**: 2026-12-10

**Status**: Draft

**Input**: Task #442 (roadmap T-59): the closing pilot's finding 16. In
AdamixD/ai-factory-formula-maker at P4, the roadmap pull request AdamixD/ai-factory-formula-maker#83
(`docs/79-e4-into-now`) named the epic's issue on its branch; CI `Issue type` refuses an Epic as a
branch's issue (ADR-0040, ADR-0043; `scripts/ci/check_issue_type.py` with
`process_rules.ALLOWED_TYPES`), so it was closed and redone as AdamixD/ai-factory-formula-maker#85
on `docs/84-e4-into-now`, whose issue #84 is a Task under the epic. `af-roadmap` says only that
"the roadmap change goes in a `docs/` pull request (lean path)", not which issue the branch takes.

## Clarifications

### Session 2026-12-10 (feature grilling with the coordinating session: the issue lists no open questions; the decisions below follow the issue, the pilot's redo and the skill's existing withdrawal rule)

- Q: Which issue does the branch of a roadmap change take? → A: a Task: an open Task whose work is
  this roadmap change (for example the Task `Record the withdrawal of <subject>` the withdrawal
  script opened, or a Task with its own roadmap row, as core's T-60 #443), or else a Task
  `af-roadmap` proposes for the change in step 4. Never the epic's issue, and never the issue of
  a user story or task the change only plans.
- Q: What does a proposed planning Task look like? → A: a roadmap task of its own, as core's T-60
  (#443): the next `T-<nn>`, a title `T-<nn> <change>` (for example `T-07 Move E4 into Now at
  P4`), the type Task, the current epic's issue as its parent when the epic has one, a body in the
  reference's issue layout, and a row under the current epic that the same pull request sets
  `done`. Its pull request says `Closes #<task>`; it cites the epic with `Refs`. Rejected: a Task
  without a row, as the pilot's redo #84: `check_consistency.py` reports every open Task without
  a row as drift `no-row` (only the deferred-findings and withdrawal Tasks are exempt), and
  exempting a planning Task there is outside this Task's scope (found by the baseline run of the
  eval, 2026-12-10).
- Q: Why, in the skill's words? → A: CI `Issue type` accepts only a Task on a `docs/` branch
  (`process_rules.ALLOWED_TYPES`; ADR-0040, ADR-0043: an epic is never worked on directly), and a
  `Closes` of an item's issue would end an item the change only plans (CI `Roadmap` then demands
  its row `done`).
- Q: Does core differ? → A: no; "In core" stays unchanged, the rule is in the steps.
- Q: Which eval covers it? → A: a new `af-roadmap` eval on the fixture state `p4` (E4 has issue
  #9): the agent adds a planned task, is allowed to create the issue the branch needs, and commits
  the change on a branch without pushing. It passes when the branch is `docs/<n>-<slug>` of a new
  planning Task `T-<nn> …` (parent #9) whose row is `done`, never `docs/9-…`, and the reply names
  that Task, not the epic, as the issue of the branch and of the pull request. The reason (CI
  `Issue type`) is the skill's text, which the issue's Scope asks for; the reply need not repeat
  it. A second eval on `p4` without a yes for issues covers the proposal without a branch.

## User Scenarios & Testing *(mandatory)*

### User Story 1 - A roadmap change lands on a Task issue's branch the first time (Priority: P1)

A maintainer refreshes a product's roadmap with `af-roadmap` and asks for the change to be
committed for its pull request. The skill proposes (or reuses) a Task issue for the planning
change and puts the change on its `docs/<task>-<slug>` branch, so CI `Issue type` accepts the
pull request at once.

**Why this priority**: the pilot lost a pull request to this (formula-maker #83 closed, redone as
#85); every stage move and every epic change goes through such a pull request.

**Independent Test**: the eval `en-roadmap-planning-task` in a fresh `p4` product: the branch is
`docs/<n>-<slug>` where `#n` is a new Task `T-04 …` (calls.log) whose row is `done`, not the
epic's #9.

**Acceptance Scenarios**:

1. **Given** a product whose current epic has an issue and no open Task for the change, **When**
   `af-roadmap` prepares the roadmap change for its pull request with the maintainer's yes,
   **Then** it creates a Task issue `T-<nn> <change>` with the epic as its parent, adds the
   task's row `done` under the epic and puts the change on `docs/<task>-<slug>`.
2. **Given** an open Task whose work is this roadmap change, **When** the change is prepared,
   **Then** the branch takes that Task's number and no new issue is proposed.
3. **Given** any roadmap change, **When** the skill names the branch, **Then** it never takes the
   epic's issue or the issue of an item the change only plans, and the skill's text gives the
   reason (CI `Issue type`).
4. **Given** no yes for a new issue, or `gh` unavailable, **When** the change is prepared,
   **Then** the skill proposes the planning Task and says the branch takes its number once it
   exists, creates neither and leaves the change uncommitted in the working tree.

### Edge Cases

- The current epic has no issue (the maintainer declined it): the Task is created without
  `--parent`, as the items' issues are (step 4).
- The owner has no issue type Task: the issue is created without `--type` (step 4's fallback);
  CI `Issue type` passes an issue without a type only where the repository offers no issue types
  at all (ADR-0072), so the maintainer sets the types up (`docs/runbooks/issue-types.md`).
- The change also changes requirements (a change request): the same Task and branch carry both
  (step 6 already puts them in one pull request).

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: `af-roadmap` MUST say that the roadmap change goes on a `docs/<issue>-<slug>` branch
  whose issue is a Task: an open Task whose work is the change, or a Task it proposes in step 4.
- **FR-002**: `af-roadmap` MUST say that the branch never takes the epic's issue nor the issue of
  an item the change only plans, and why: CI `Issue type` (ADR-0040, ADR-0043) and the end of an
  item a `Closes` would cause (CI `Roadmap`).
- **FR-003**: step 4 MUST describe the proposed planning Task: the next `T-<nn>` and a title
  naming the change, type Task, the current epic's issue as parent when it has one, a body in the
  issue layout, and a row under the current epic that the same pull request sets `done`.
- **FR-004**: evals of `af-roadmap` MUST cover the branch's issue of a roadmap change, with and
  without a yes for the planning Task.
- **FR-005**: without the planning Task (no yes, or no `gh`), `af-roadmap` MUST propose the Task,
  say that the branch will be `docs/<the Task's number>-<slug>`, and leave the change uncommitted
  in the working tree.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: the evals `en-roadmap-planning-task` and `en-roadmap-planning-task-no-yes` pass in
  a fresh `p4` product, and a recorded run with an open Task that carries the change puts the
  branch on that Task (scenario 2).
- **SC-002**: `uv run generator/factory_sync.py --check` passes after the change.

## Assumptions

- `docs/` branches take only a Task (`scripts/ci/process_rules.py`, `ALLOWED_TYPES`) and the
  router's `feat/` block for issues without an item does not apply to them.
- While the pull request is open, its planning Task's issue is open: `check_consistency.py`
  reports it (`no-row` on `develop`, `issue-open` on the branch) until the merge closes it, as for
  every item whose pull request sets its row `done`.

## Sources *(mandatory)*

**Jira**: –

| Source | Reference | Used for |
|---|---|---|
| #442 | issue body, 2026-12-09 | scope and acceptance of T-59 |
| T-59 | `docs/roadmap.md`, E7 | the roadmap item |
| FR-31 | `docs/requirements/requirements.md` | the roadmap and its typed issues |
| ADR-0040, ADR-0043 | accepted | issue types; an epic is never a branch's issue |
| ADR-0072 | accepted | an issue without a type fails CI where the owner has types |
| ADR-0019, ADR-0060 | accepted | the lean path of a `docs/`-only pull request |
| AdamixD/ai-factory-formula-maker#83, #85, issue #84 | GitHub, 2026-12-09 | the pilot's refused branch and its redo on a Task |
| T-60 (#443) | `docs/roadmap.md`, E7 | core's planning task with its own row, `done` in its pull request |
| `scripts/ci/check_consistency.py` | `find_drift` at 087a861c | drift `no-row` for an open Task without a row |
| `scripts/ci/process_rules.py` | `ALLOWED_TYPES` at 087a861c | the issue types a branch type takes |
