# Feature Specification: Consistency guard – the plan and the records stay in step with merged work

**Feature Branch**: `feat/373-consistency-guard`

**Created**: 2026-12-09

**Status**: Draft

**Input**: Issue #373 (type Task, roadmap T-41, epic E7 #379): core keeps its plan and registers in
step with merged work by itself: after a merge or a release, no roadmap row, register row, epic
issue, review finding or branch is left in a state that contradicts GitHub. The coordinator's
consistency checks of 2026-12-08 and 2026-12-09 found drift that no check caught while every CI
check was green: nine roadmap rows not `done` though their issues were closed by merged pull
requests; ADR-0073, ADR-0074 and ADR-0075 merged and still `proposed`; FR rows left `accepted`
after their items were done; epic E3 #183 open after `v0.2.0`; no release Task for `v0.3.0`; an
open issue (#295) without a roadmap row; review findings left `open` without an issue; branches
and worktrees of merged work left behind; a `fix/` branch pushed for a Task issue, caught only by
CI, whose rename closed the pull request (#366 → #367).

## Clarifications

### Session 2026-12-09 (feature grilling, the maintainer's answers in this session)

- Q1: Where does a roadmap row move to `done`? → A: in the pull request itself; CI refuses a pull
  request that closes its item's issue and leaves the item's row not `done` (not the merge train,
  not a bot pull request after the merge).
- Q2: Which checks run in CI on every pull request and which only at the release gate? → A: CI on
  every pull request checks only what that pull request touches (its item's row, its review
  record, the statuses of requirements its rows cite); the comparison of the whole roadmap with
  GitHub is one script, run by the release gate (it refuses) and by the router (a gate). A pull
  request does not fail for drift it did not cause.
- Q3: Do products get the same checks for their own roadmap and records? → A: yes, through the
  managed files they already sync (the roadmap and review record checks, the router, the pre-push
  hook, the new scripts); the release part stays in core, which alone has the release script. The
  stricter product checks make the change breaking (ADR-0074, 1.5): the pull request carries `!`.
- Q4: May a P3 finding stay `open` in the last review round ("knowingly dropped")? → A: no. Every
  finding of the last round is resolved: a P3 is `fixed in`, `overridden:` (outside a narrow
  round) or `deferred: #<issue>`, in the same deferred-findings issue that `af-pr` opens for P2
  findings. The review requirement changes accordingly (CR; FR-46, see the clarify session).
- Q5: How does CI know that a pull request completes its item? → A: its description closes the
  branch's issue (`Closes`, `Fixes` or `Resolves #<issue>`, the keywords with which GitHub closes
  the issue); `Refs #<issue>` marks partial work (a release prep, a hotfix into `main`) and needs
  no `done` row.
- Q6: When must a requirement move from `accepted` to `implemented`? → A: when every roadmap item
  that cites it is `done` or `dropped` and at least one is `done`; then its register status is
  `implemented` or `verified`. Checked offline on every pull request by the roadmap check.
- Q7: What does the release gate check? → A: every release: the release Task exists (an open issue
  with a roadmap row) and no ADR, FR or CR is `proposed` unless a roadmap row that is not `done`
  cites it (the decision is parked for later work, for any number of releases; the maintainer
  asked whether this forbids any `proposed` row – it does not). A minor or major release also
  needs every item of the current epic `done`, `dropped` or `deferred`. Publishing closes the
  release Task's issue always and the epic's issue on a minor or major release.
- Q8: Where is the branch type checked against the issue type before the first push? → A: in the
  managed pre-push hook, with the rule of CI `Issue type`; without `gh` or on a GitHub error it
  warns and lets the push through (CI still checks).
- Q9: How is merged work cleaned up? → A: the repository setting "Automatically delete head
  branches" (already on in core; product bootstrap turns it on; the global check reports it off)
  plus a managed clean-up script that lists by default and with a yes deletes remote branches of
  closed pull requests, local branches whose pull request merged or closed, and their clean
  worktrees – never a worktree with changes and never the current one; `af-merge` offers it after
  a merge. The maintainer asked why not the repository setting alone: it does not delete branches
  of pull requests closed without a merge, local branches or worktrees, and it lives outside the
  repository, so no check sees it.
- Q10: What does the router's consistency gate block? → A: `release` and `stage`, not the work on
  an item; when GitHub cannot answer, the gate is unknown and blocks nothing.
- Q11: Who sets the release Task's row (and the epic's on a minor or major release) to `done`,
  given that the release issue closes only at publish and publishing does not write to `develop`?
  → A: the release prepare step, in the same commit as the changelog section; the global check
  tolerates a `done` row with an open issue for that Task and epic until the version's tag exists.
  An exception to "`af-roadmap` is the roadmap's only writer", stated in the docs.
- Q12: How are the decisions recorded? → A: a new FR "Consistency guard" and one CR that adds it
  and changes FR-43 (no open P3); FR-31 and FR-32 stay as they are and the new FR cites them; a
  new ADR (proposed) holds the decisions; T-41's row cites the new FR. IDs come from the
  coordinator.

### Session 2026-12-09 (clarify)

- Q: Does the release gate treat a `proposed` NFR like a `proposed` ADR, FR or CR? → A: yes (the
  maintainer): a `proposed` NFR blocks unless a roadmap row that is not `done` cites it (NFR-12 was
  left `proposed` with ADR-0074 on 2026-12-08).
- Q: What happens to rows and statuses that already break the new pull-request rules on
  `develop`? → A (recorded by the agent, a consequence of Q6): this pull request fixes them,
  because its own CI runs the new rules: FR-31, whose items are all `done`, moves to
  `implemented`. The rule applies to `accepted` requirements only (Q6: "accepted →
  implemented"): the new FR rows of this pull request are `proposed` until the maintainer
  accepts them, as every new row (`af-requirements`), and the consistency check lists them
  (`unparked`) until then.
- Q: Which requirement does the no-open-P3 change touch? → A (recorded by the agent): FR-46, the
  current review requirement (FR-43 is `deprecated (→ FR-46)` since CR-012); the CR replaces it
  with a new row, as CR-012 replaced FR-43.
- Q: Does a `dropped` row park a `proposed` decision (Q7 says "a row that is not `done`")? → A
  (recorded by the agent, review round 1, R1-1): no – a dropped item's work will not come, so its
  decision is accepted or rejected like one on merged work; only a row of work still ahead
  (neither `done` nor `dropped`) parks it.
- Q: Does the row rule read only the branch's own issue? → A (recorded by the agent, from the
  coordinator's finding of 2026-12-09): no – every issue the description closes that a roadmap
  row names. #381 closed #246 (US-24, `planned`) with "fix #246's type" in its Decisions; GitHub
  closes an issue on its keywords anywhere in the description.
- Q: Which pull requests does the row rule read? → A (recorded by the agent): pull requests into
  `develop` that name a work branch; a push, a sync pull request and a release pull request into
  `main` have no description to read or no item, and the rule passes.

## User Scenarios & Testing *(mandatory)*

### User Story 1 - A pull request that finishes an item leaves no stale row or status (Priority: P1)

An author finishes a roadmap item. The pull request closes the item's issue, so CI requires the
item's row to be `done` in the same pull request, and the status of every requirement whose last
item this was to be `implemented`. Nothing is left for a later hand clean-up.

**Why this priority**: nine rows and several FR statuses drifted in one merge wave; this is the
most frequent class.

**Independent Test**: a fixture roadmap and register, a head branch and a pull request description
run through the roadmap check give the expected errors and passes.

**Acceptance Scenarios**:

1. **Given** branch `feat/12-x`, a roadmap row with issue `#12` in state `in-progress` and a
   description `Closes #12`, **When** CI `Roadmap` runs, **Then** it fails naming the row and the
   fix (set it `done`).
2. **Given** the same with `Refs #12`, **When** CI runs, **Then** the row rule passes.
3. **Given** the row is `done` and closes `#12`, **When** CI runs, **Then** it passes.
4. **Given** a branch whose issue has no roadmap row (a Bug), **When** CI runs, **Then** the rule
   does not apply.
5. **Given** FR-07 cited by two items, one `done` and one `dropped`, and FR-07 `accepted`, **When**
   the roadmap check runs, **Then** it fails naming FR-07 and the status it needs.
6. **Given** FR-07 cited by one `done` item and one `planned` item, **When** the check runs,
   **Then** FR-07 may stay `accepted`.

---

### User Story 2 - No review finding disappears without an issue (Priority: P1)

The last review round has no `open` finding at all: a P3 is fixed, overridden or deferred to the
deferred-findings issue like a P2.

**Why this priority**: open findings without an issue were found and fixed by hand (#372).

**Independent Test**: fixture review records through the review record check.

**Acceptance Scenarios**:

1. **Given** a last round with a P3 `open`, **When** CI `Review record` runs, **Then** it fails
   naming the finding and the allowed statuses.
2. **Given** a narrow last round with a P3 `deferred: #88`, **When** CI runs, **Then** it passes.
3. **Given** an earlier round with a P3 `open` that the last round no longer lists, **When** CI
   runs, **Then** that earlier round's P3 is not refused (only the last round decides, as today
   for P2).

---

### User Story 3 - One command shows every drift between the plan and GitHub (Priority: P1)

A maintainer or the router runs one consistency check that compares the roadmap and the registers
with GitHub and names each drift with its fix: a closed item issue whose row is not `done` (or
`dropped`); a `done` or `dropped` row whose issue is open; an open Task or User Story issue with no
row (deferred-findings issues excepted); a `proposed` ADR, FR, NFR or CR that no open row cites; the
repository setting that deletes merged branches turned off.

**Why this priority**: it is the repeatable form of the coordinator's check and the input of the
release gate and the router gate.

**Independent Test**: the check run against fixture roadmaps with recorded GitHub answers gives
the expected list; the router shows a `consistency` gate that blocks the stage move (the release
is refused by the prepare step, which runs the same check).

**Acceptance Scenarios**:

1. **Given** the state of 2026-12-08 (rows `in-progress` with closed issues, an ADR merged and
   `proposed`, an open Task without a row, an open epic after its release), **When** the check
   runs, **Then** it lists each of them and exits non-zero.
2. **Given** an ADR `proposed` and cited by a `planned` row, **When** the check runs, **Then** it
   is not listed.
3. **Given** a release prepared but not yet tagged, **When** the check runs, **Then** the release
   Task's `done` row with an open issue (and, for a minor or major release, the epic's) is not
   listed.
4. **Given** GitHub cannot answer, **When** the router runs, **Then** it reports the consistency
   state as unknown and adds no blocking gate.

---

### User Story 4 - A release is refused while the plan is behind, and it closes its issues (Priority: P2)

The release prepare step refuses with the list of causes when the consistency check fails, when
the release Task has no open issue or no row, or – for a minor or major release – when an item of
the current epic is not finished. When it passes, it writes the changelog section and sets the
release Task's row (and the epic's, for a minor or major release) to `done` in one commit.
Publishing closes the release Task's issue and, for a minor or major release, the epic's issue.

**Why this priority**: the release is where drift of a whole stage was found; it closes the epic
and the release Task, which were left open before.

**Independent Test**: the prepare and publish steps run against a fixture repository with a fake
GitHub give the expected refusals, commit content and issue closes.

**Acceptance Scenarios**:

1. **Given** a release issue without a roadmap row, **When** prepare runs, **Then** it refuses and
   names the missing row.
2. **Given** a minor release while an item of the epic is `planned`, **When** prepare runs,
   **Then** it refuses and names the item (move it or finish it).
3. **Given** a patch release while the epic has `planned` items, **When** prepare runs, **Then**
   it does not refuse for them and sets only the release Task's row `done`.
4. **Given** publish of a minor release succeeded, **Then** the release issue and the epic's issue
   are closed with a comment naming the version.

---

### User Story 5 - A branch of the wrong type never reaches the remote (Priority: P2)

Pushing a new work branch checks its type against its issue's type before the push, with the
same rule as CI `Issue type`.

**Why this priority**: renaming a pushed branch closed a pull request (#366 → #367).

**Independent Test**: the hook run with a fake `gh` refuses `fix/12-x` for a Task issue, lets
`feat/12-x` through, and warns without refusing when `gh` fails.

**Acceptance Scenarios**:

1. **Given** issue #12 of type Task, **When** `fix/12-x` is pushed for the first time, **Then** the
   push is refused with the allowed branch types.
2. **Given** `gh` is missing or GitHub does not answer, **When** the branch is pushed, **Then** the
   hook warns and the push goes on.
3. **Given** a branch that already exists on the remote, **When** it is pushed again, **Then** the
   hook does not call GitHub.

---

### User Story 6 - Merged work leaves no branches or worktrees behind (Priority: P3)

After a merge, a clean-up command lists the remote branches of closed pull requests, the local
branches of merged or closed pull requests and their worktrees, and deletes them on a yes.

**Why this priority**: clutter, not wrong state; it slows the coordinator and hides live work.

**Independent Test**: the command run in a fixture clone with a fake GitHub lists and deletes the
expected branches and worktrees and keeps the rest.

**Acceptance Scenarios**:

1. **Given** a local branch whose pull request merged at its tip and a clean worktree on it,
   **When** the command runs with a yes, **Then** both are removed.
2. **Given** a worktree with uncommitted changes, **When** the command runs, **Then** it is kept
   and listed with the reason.
3. **Given** a local branch with commits that are not in its pull request, **When** the command
   runs, **Then** it is kept and listed with the reason.
4. **Given** no yes, **When** the command runs, **Then** it only lists.

### Edge Cases

- A pull request with several closing keywords: every closed issue that a roadmap row names needs
  its row `done`, the branch's own and any other item's (clarify session); a closed issue without
  a row (a Bug) is outside the rule.
- A row with several `#` issues does not exist (one issue per row); an item without an issue is
  outside the issue rules.
- An issue closed as "not planned": its row must be `dropped` or `done` (either ends the item).
- A repository without issue types: open issues cannot be told apart, so the "open Task or User
  Story without a row" rule is skipped and the report says so.
- A sync pull request from core, a release pull request into `main` and a push to `develop` have no
  item: the pull-request rule does not apply.
- An epic row of the next horizon (`Next`, `Later`) with an open issue is fine; only `done` or
  `dropped` rows need closed issues.
- A deferred-findings issue (title `Deferred review findings of #…`) needs no row (ADR-0054).
- The current branch, `main`, `develop` and a worktree with changes are never deleted.

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: The roadmap check MUST, given the head branch and the pull request description, fail
  when the description closes an issue (the branch's own or another item's) whose roadmap row is
  not `done`.
- **FR-002**: The roadmap check MUST fail for a requirement that is still `accepted` when every
  roadmap item citing it is `done` or `dropped` and at least one is `done`; a `proposed` one waits
  for the maintainer and the consistency check reports it (`unparked`).
- **FR-003**: The review record check MUST fail for any `open` finding of the last round, whatever
  its severity, naming the allowed statuses; the lean path's description rules are unchanged.
- **FR-004**: A consistency check MUST compare the roadmap and the registers with GitHub and list
  each drift of the classes in User Story 3 with its fix; exit codes distinguish "no drift",
  "drift" and "GitHub could not answer".
- **FR-005**: The consistency check MUST treat a `proposed` ADR, FR, NFR or CR as parked when a roadmap
  row that is neither `done` nor `dropped` cites its ID (a dropped item's decision is not parked:
  its work will not come), and MUST tolerate the `done` rows of a prepared release's
  Task and epic until the version's tag exists.
- **FR-006**: The router MUST report a gate `consistency` when the check finds drift, blocking the
  stage move (`blocks: stage`; the release is blocked by FR-007, which runs the same check), and
  report the check as unknown without a gate when GitHub cannot answer.
- **FR-007**: The release prepare step MUST refuse while the consistency check fails, while the
  release issue is not open or has no roadmap row, and, for a minor or major release, while an
  item of the current epic is not `done`, `dropped` or `deferred`; it MUST name each cause.
- **FR-008**: The release prepare step MUST set the release Task's row to `done`, and for a minor
  or major release the current epic's row, in its changelog commit.
- **FR-009**: Publishing a release MUST close the release Task's issue, and for a minor or major
  release the epic's issue, with a comment naming the version; a failure to close is reported and
  does not undo the release.
- **FR-010**: The pre-push hook MUST refuse the first push of a work branch whose issue's type the
  branch type does not take, by the rule of CI `Issue type`, and MUST warn and let the push
  through when GitHub cannot answer.
- **FR-011**: A clean-up command MUST list, and on a yes delete, remote branches of closed pull
  requests with no open pull request, local branches whose latest pull request merged or closed at or ahead of
  the branch's tip (the branch holds nothing the pull request lacks), and clean worktrees of those branches; it MUST never delete `main`, `develop`,
  the current branch or a worktree with changes, and MUST name why it keeps each candidate.
- **FR-012**: Products MUST receive FR-001–FR-006 and FR-010–FR-011 through managed files; the
  CI `Roadmap` job MUST pass the pull request's head branch and description to the roadmap check.
- **FR-013**: `af-pr`, `af-code-review`, `af-merge`, `af-roadmap`, the release runbook and the
  product bootstrap instructions MUST describe the new rules (no open P3, the row `done` in the
  pull request, the clean-up step, the release rows written by prepare, the repository setting).

### Key Entities

- **Roadmap item**: a row with ID, FR, state and issue; its issue's state must agree with it.
- **Requirement status**: a register row's status; follows its items once they end.
- **Release Task**: the Task issue and row of a release; written `done` by prepare, closed at
  publish.
- **Drift**: one disagreement between the repository and GitHub, with its fix.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: Repeating the coordinator's checks of 2026-12-08 after a merge wave and after a
  release finds zero drift that the guard does not report or refuse.
- **SC-002**: Each of the ten classes of the issue's context is refused or reported by a check or
  removed by a step; the mapping is in the plan and the tests.
- **SC-003**: A pull request fails only for drift in its own item, review record or requirement
  statuses; no pull request fails for a GitHub state it did not change.
- **SC-004**: A wrong branch type is refused before the push in 100% of pushes where GitHub
  answers.

## Assumptions

- Core and products use GitHub with `gh`; the release gate and the router already depend on it.
- One issue per roadmap row; the branch names its issue (GR-GIT-003).
- The repository setting is turned on by the maintainer; the guard reports it, it does not change
  it (AGENTS.md: no repository settings without approval).
- Existing review records of merged spec directories are not re-checked (the check reads only the
  spec directories a pull request adds).
- Fixing the drift present today is not part of this item (T-40, T-45), except rows and statuses
  this pull request's own checks require.

## Sources *(mandatory)*

| Source | Reference | Used for |
|---|---|---|
| #373 | 2026-12-08 | the item, scope, open questions and acceptance |
| FR-31 | accepted | the roadmap and its CI check |
| FR-32 | implemented | the release versioning that the gate extends |
| FR-46 | implemented | the review record rules that change (no open P3) |
| ADR-0044 | accepted | the core roadmap, its epics and issues |
| ADR-0054 | accepted | deferred-findings issues and their gate |
| ADR-0056 | accepted | narrow rounds and P3 statuses |
| ADR-0060 | accepted | the release flow, prepare and publish |
| ADR-0040 | accepted | issue types and the branch type table |
| ADR-0074 | accepted | the breaking-change definition (`!`) |
| ADR-0064 | accepted | managed files reach products through sync |
