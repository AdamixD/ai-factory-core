# Feature Specification: Jira In Progress from the GitHub claim, tracker-sync on events (#593)

**Feature Branch**: `feat/593-jira-claim-in-progress`

**Created**: 2026-12-11

**Status**: Draft

**Input**: User Story #593, roadmap item US-54 of epic E8 (#414): a Jira ticket shows the work under way.
An issue that someone has claimed (it has an assignee) is In Progress even while the work lives only in
a local session, and `tracker-sync` follows issue and pull-request events instead of waiting for the next
merge. Today In Progress needs a work branch on `origin` without a pull request, and sessions push the
branch together with the pull request, so tickets jump from To Do to In Review; the bot runs only on a
push to `develop` or `main` and on an hourly schedule. The Jira status verification of 2026-12-11 found
seven active sessions and no Story, Task or Bug in In Progress, three tickets waiting for In Review and
six items without a ticket, because their roadmap rows stood only on their pull-request branches.
ADR-0109 (proposed) records the decision; the requirement is FR-65 (CR-027); FR-49 stays as it is.

## Clarifications

### Session 2026-12-11 (feature grilling, `af-grilling`; the maintainer answered every question)

- Q: What signals that work is under way? → A: the claim on GitHub: an open issue with an assignee and no
  open pull request is In Progress. A work branch on `origin` still counts too.
- Q: Who counts? → A: any assignee, a person working without an agent included.
- Q: When does the bot run? → A: also on events: mode `project` on `issues` (opened, assigned,
  unassigned, closed, reopened) and on `pull_request` (opened, reopened, ready_for_review, closed); the
  hourly `full` stays as a safety net.
- Q: An item without a row on `develop`? → A: its row reaches `develop` before the work (`af-roadmap`, a
  lean pull request); the router checks the row on `develop`, not on the branch. The Ref of ADR-0079 is
  unchanged.
- Q: Who sets the claim? → A: the script that creates the work branch (the specify hook and the lean
  `docs/` branch script), with `--add-assignee @me`; choosing the item is the approval for the claim, in
  the lead's session and in a worker alike.
- Q: When does a claim end? → A: closing the issue ends it; a pause (`af-handoff`) keeps it; a withdrawal
  (ADR-0082) and an explicit abandonment remove it.
- Q: A stale claim? → A: the drift `stale-claim` in `check_consistency.py`: assigned for 5 working days
  with no branch on `origin` and no pull request; a warning, not a block.
- Q: Precedence? → A: the Done rules → an open pull request (In Review) → a branch or an assignee (In
  Progress) → the row's state. The claim wins over a `planned` or `ready` row.
- Q: Products? → A: in the same sync (the managed workflow and script); not breaking.
- Q: Plan? → A: a User Story under E8 in v0.4.0, first in the queue; the maintainer reopened the v0.4.0
  scope for it.

### Planning review (#594), 2026-12-11

- Q: How does a pull-request event reach the bot without giving the Jira token to the pull request's
  code? → A: a relay job without secrets and without the Environment dispatches mode `project` on
  `develop`; it skips a pull request from a fork; no `pull_request_target`.

## User Scenarios & Testing *(mandatory)*

### User Story 1 - See claimed work as In Progress in Jira (Priority: P1)

A person who follows the work in Jira (the maintainer, the product owner) sees an item In Progress as
soon as someone starts it in a local session, without any push, and sees it return to its plan state
when the claim is removed.

**Why this priority**: it is the story's value: Jira shows the work as it is, including local work.

**Independent Test**: run the bot against the fake Jira and the fake GitHub with an open issue of a
`ready` row that has an assignee and no branch or pull request; its ticket is In Progress; remove the
assignee and run again: To Do.

**Acceptance Scenarios**:

1. **Given** an open issue of a `ready` or `planned` row with an assignee, no work branch on `origin` and
   no open pull request, **When** a run projects, **Then** its ticket is In Progress.
2. **Given** the same issue with an open pull request (a draft included), **When** a run projects,
   **Then** its ticket is In Review.
3. **Given** a claimed issue whose assignee is removed, **When** a run projects, **Then** its ticket
   returns to its row's state.
4. **Given** an open Bug issue with an assignee and no pull request, **When** a run projects, **Then** its
   ticket is In Progress.
5. **Given** an intake issue with an assignee, **When** a run projects, **Then** its ticket keeps its
   intake state.
6. **Given** a `dropped` row, a `T-` row `done` or a closed issue with an assignee, **When** a run
   projects, **Then** the Done rules decide, as before.

---

### User Story 2 - The claim follows the work (Priority: P1)

A session (the lead's or a worker's) or a person creating a work branch for an issue claims the issue
in the same step; a withdrawal or an explicit abandonment ends the claim; a pause keeps it.

**Why this priority**: without the claim being set where the work starts, the rule of story 1 has no
signal.

**Independent Test**: run the branch-creating script with a stub `gh` in a throwaway repository: the
branch is created and the stub records `issue edit <N> --add-assignee @me`; run the withdrawal with a
stub GitHub: the assignees of the withdrawn issues are removed.

**Acceptance Scenarios**:

1. **Given** an issue, **When** the branch-creating script creates its work branch (any type: the full
   path through the specify hook, a lean `docs/` branch, a fix), **Then** the issue is assigned to the
   person running it and the script's output says so.
2. **Given** a dry run of the script, **When** it runs, **Then** it claims nothing.
3. **Given** `gh` is missing, not signed in or refuses, **When** the script creates the branch, **Then**
   the branch is still created, the script warns that the claim was not made and names the command to
   claim by hand, and exits 0.
4. **Given** a confirmed withdrawal of an open issue with assignees, **When** it runs, **Then** the
   assignees of each issue it closes are removed and the preview names that step.
5. **Given** a session that ends with a pause (`af-handoff`), **When** it ends, **Then** the claim stays;
   **given** the person abandons the item, **Then** the agent removes their assignment.

---

### User Story 3 - The bot follows issue and pull-request events (Priority: P1)

The maintainer sees a ticket move within a run of the event: In Progress after the claim, In Review after
the pull request opens, without a merge; the Jira token never reaches a pull request's own code.

**Why this priority**: the claim and the pull request are only visible when the bot runs; today it runs
after a merge or hourly.

**Independent Test**: read the managed workflow: its triggers, that the job holding the token never runs
on a pull-request event, and that the relay job has no secret, no Environment, only `actions: write`,
skips fork pull requests and dispatches mode `project` on `develop`; run the mode step and the relay's
step with stubs.

**Acceptance Scenarios**:

1. **Given** an issue is opened, assigned, unassigned, closed or reopened, **When** the workflow runs,
   **Then** it runs the bot in mode `project` with the token, from the default branch.
2. **Given** a pull request from the repository is opened, reopened, marked ready for review or closed,
   **When** the workflow runs, **Then** a relay job without secrets dispatches the workflow in mode
   `project` on `develop`, and no job of that run gets the token.
3. **Given** a pull request from a fork, **When** the workflow runs, **Then** it dispatches nothing.
4. **Given** a product without the overlay, **When** any event fires, **Then** nothing calls Jira and
   nothing is dispatched.
5. **Given** runs triggered close together, **When** they run, **Then** only one bot run writes at a time.

---

### User Story 4 - An item has its row on `develop` before its work (Priority: P2)

A session starting a `feat/` branch is refused by the router unless the roadmap of `develop` names the
issue's item; a row that exists only on the branch does not count.

**Why this priority**: an item has a ticket only when its row is on `develop`; without the gate, items
whose rows travel with their work have no ticket while they are worked on.

**Independent Test**: in a throwaway repository, a `feat/` branch whose issue's row is added only on the
branch gets the gate `not-in-roadmap`; with the row on `develop` it does not.

**Acceptance Scenarios**:

1. **Given** a `feat/` branch whose issue's row is only on the branch, **When** the router reads the
   state, **Then** it shows the gate `not-in-roadmap` and names `develop`.
2. **Given** the row is on `develop` (local `develop` or `origin/develop`), **When** the router reads the
   state, **Then** there is no such gate, whatever the branch's own roadmap says.
3. **Given** `develop` has no roadmap, **When** the router reads the state of a `feat/` branch, **Then**
   it shows the gate and says the roadmap is missing on `develop`.

---

### User Story 5 - A forgotten claim is visible (Priority: P3)

The maintainer sees an issue that has been claimed for 5 working days without a branch on `origin` or a
pull request, as a warning that blocks nothing.

**Why this priority**: an assignee says "someone took it", not "a session is alive"; a forgotten claim
keeps a ticket In Progress.

**Independent Test**: run the consistency rules on built facts: an issue assigned 5 working days ago with
no branch and no pull request is listed as `stale-claim`; the exit code stays 0 when it is the only
finding.

**Acceptance Scenarios**:

1. **Given** an open issue whose current assignment is 5 or more working days old, with no work branch on
   `origin` and no pull request, **When** `check_consistency.py` runs, **Then** it lists `stale-claim`
   with the issue, the assignees, the age and the fix, as a warning.
2. **Given** only warnings, **When** it runs, **Then** it exits 0, the router's gate `consistency` stays
   open and the release is not refused.
3. **Given** a claimed issue with a branch on `origin` or an open or merged pull request, or claimed for
   less than 5 working days, **When** it runs, **Then** it lists nothing for it.

### Edge Cases

- An issue with several assignees: any assignee counts; the claim adds the person running the script and
  keeps the others.
- An issue already assigned to the person: the claim changes nothing and succeeds.
- An epic's issue with an assignee: the state rule applies (In Progress); `stale-claim` skips epics,
  which are never worked on directly.
- An intake issue: its assignee is the intake claim (ADR-0080): no In Progress, no `stale-claim`.
- A `done` row whose issue is still open: In Progress as before (spec 429); the claim does not change it.
- A pull request closed without a merge: the issue goes back to the claim or the row's state on the next
  run.
- The relay's dispatch fails (the workflow not yet on `develop`, a GitHub outage): the relay job fails
  visibly; the hourly `full` still catches up.
- A burst of events: the runs queue on the one writer; GitHub keeps one pending run and replaces older
  pending ones, and the last run computes the current state.
- The bot's own writes to issues (the intake gate) use the workflow's token and so start no new run.
- A Dependabot pull request: its token is read-only and cannot dispatch, so the relay skips it; the next
  push or the hourly `full` carries it.
- A weekend: working days are Monday to Friday in UTC; public holidays are not counted out.

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: The bot MUST compute In Progress for the ticket of an open issue of an `E`, `US-` or `T-`
  roadmap row or of a Bug issue that has no open pull request and has at least one assignee or a work
  branch `<type>/<N>-…` on `origin`, whatever its row's state; an open pull request (a draft included)
  MUST still give In Review, and the Done rules (ADR-0081, ADR-0094) MUST still come first.
- **FR-002**: The bot MUST NOT count the assignee of an issue labelled `intake`; an intake ticket keeps
  its intake states (ADR-0080).
- **FR-003**: The branch-creating script of the core extension (used by the specify hook and for every
  other work branch, the lean `docs/` branch included) MUST, after creating the branch and not in a dry
  run, assign the issue to the person running it (`gh issue edit <N> --add-assignee @me`) and report the
  outcome in its output.
- **FR-004**: When the claim cannot be made (no `gh`, not signed in, refused), the script MUST keep the
  branch, warn with the reason and the command to claim by hand, and exit 0.
- **FR-005**: A confirmed withdrawal (`scripts/withdraw.py --yes`) MUST remove the assignees of every
  issue it closes, after closing the pull requests and the issues; its preview MUST name the step. An
  issue that was already closed keeps its assignees (its claim ended with the close).
- **FR-006**: The skills that start, pause and end work MUST say: the branch-creating script claims the
  issue (a worker's start of an item covers the claim of its issue, ADR-0100 as refined by ADR-0109); a
  pause keeps the claim; an explicit abandonment removes the person's assignment
  (`gh issue edit <N> --remove-assignee @me`); a worker and the lead create work branches only through
  the script.
- **FR-007**: The managed workflow MUST run the bot in mode `project` on `issues` events (opened,
  assigned, unassigned, closed, reopened), with the token and the Environment `jira` as for a push.
- **FR-008**: On `pull_request` events (opened, reopened, ready_for_review, closed) the managed workflow
  MUST give no job a secret or the Environment: a relay job with only `actions: write` MUST dispatch the
  workflow in mode `project` (not a dry run) on `develop`, only when the profile of `develop` has the
  overlay and the pull request's head is in the same repository; no job of such a run MUST run the pull
  request's own code. The workflow MUST NOT use `pull_request_target`.
- **FR-009**: The hourly `full`, the `project` after a push and the dispatch MUST stay; only one bot run
  MUST write at a time, and the relay MUST NOT wait for a bot run.
- **FR-010**: `factory sync` MUST regenerate core's copy of the workflow; products receive the workflow
  and the script with their next sync.
- **FR-011**: The router's gate `not-in-roadmap` for a `feat/` branch MUST read the roadmap of `develop`
  (`origin/develop`, else local `develop`), not of the branch's working tree, and its reason MUST name
  `develop`.
- **FR-012**: `af-roadmap` MUST say that a new `US-` or `T-` row lands on `develop` in a lean pull
  request before its work starts.
- **FR-013**: `check_consistency.py` MUST list the warning `stale-claim` for an open issue that is not
  labelled `intake`, not of type Epic and not the issue of an `E` row, whose current assignment is at
  least 5 working days old, with no work branch `<type>/<N>-…` on `origin` and no pull request (open or
  merged) of the issue; a warning MUST NOT change the exit code,
  the router's gate `consistency` or the release's refusal.
- **FR-014**: The docs MUST describe the claim, the new state rule, the triggers and the relay, and
  `stale-claim`: `docs/tech.md` ("Bot `tracker-sync`", the consistency check), `docs/runbooks/jira-overlay.md`
  (the trigger list, "When a ticket is Done", the states; and its claim that core's default branch is
  `main` corrected to `develop`), `AGENTS.md` (a worker's start covers the claim).

### Key Entities

- **Claim**: an assignee of an open issue; set by the branch-creating script, removed by a withdrawal or
  an abandonment, ended by closing the issue.
- **Relay job**: a job of the managed workflow, run on pull-request events, holding no secret, whose only
  act is the dispatch of the workflow in mode `project` on `develop`.
- **Drift warning**: a finding of `check_consistency.py` that is reported but blocks nothing
  (`stale-claim`).

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: An item whose branch was created in a local session shows In Progress in Jira on the first
  run after the claim, with no push.
- **SC-002**: Opening an item's pull request moves its ticket to In Review within one run, with no merge.
- **SC-003**: Removing the assignee returns the ticket to its row's state on the next run.
- **SC-004**: No job of a run started by a pull-request event holds the Jira token or runs the pull
  request's code.
- **SC-005**: `check_consistency.py` lists every issue assigned 5 working days without a branch or pull
  request as `stale-claim`, and exits 0 when that is its only finding.
- **SC-006**: A `feat/` branch whose item has a row only on the branch is refused by the router.

## Assumptions

- The Jira Environment `jira` admits `develop` and `main`, and the repository's default branch is one of
  them (core: `develop`), so runs of `issues` events (which GitHub starts on the default branch) get the
  token as a push does.
- `GITHUB_TOKEN` may start a `workflow_dispatch` run; other events it causes start no run.
- The time of a claim is the time of the latest `assigned` event of a current assignee, read from the
  issue's events.
- An abandonment is said in the chat; the agent removes the assignment with `gh`, no script is needed.
- The router already prints the consistency report's facts from the JSON; a warning needs no router gate.
- `factory_status.py` is shared with other work in flight: the change there is the gate's roadmap source
  only.

## Sources *(mandatory)*

**Jira**: –

| Source | Reference | Used for |
|---|---|---|
| #593 | User Story, 2026-12-11 | scope, decisions already made, acceptance |
| US-54 | `docs/roadmap.md`, epic E8 (#414) | the roadmap item |
| FR-65 | `docs/requirements/requirements.md`, proposed (CR-027) | the requirement this story implements |
| CR-027 | `docs/requirements/changes.md`, proposed | the change request and its impact list |
| ADR-0109 | proposed 2026-12-11 | the decision: the claim, the triggers, the relay, the row on `develop`, `stale-claim` |
| FR-49 | `docs/requirements/requirements.md`, accepted | the overlay, the bot as the one writer, the states |
| ADR-0078 | accepted | the workflow, the modes, the Environment `jira` |
| ADR-0079 | accepted | the Ref, unchanged |
| ADR-0080 | accepted | the assignee as the intake claim |
| ADR-0081 | accepted | the state table and the Done rules |
| ADR-0082 | accepted | the withdrawal |
| ADR-0094 | accepted | the Done rule of Task rows |
| ADR-0100 | accepted | what a worker's start of an item approves |
| ADR-0076 | accepted | the consistency check and its drift |
| ADR-0074 | accepted | the breaking-change self-assessment |
| spec 429 | `specs/429-tracker-sync-projection/spec.md`, Clarifications | the state table this story refines |
| Feature grilling | the maintainer, 2026-12-11 (Clarifications) | every decision above |
| Planning review of #594 | 2026-12-11 | the relay without secrets, no fork pull requests |
