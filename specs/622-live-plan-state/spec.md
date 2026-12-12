# Feature Specification: Plan shows the live state of each item, with the tracker's rule (#622)

**Feature Branch**: `feat/622-live-plan-state`

**Created**: 2026-12-11

**Status**: Draft

**Input**: User Story US-55 #622 (E9): Plan reads only the row state of `docs/roadmap.md` on `develop`, which
changes only by merges, and Bugs and Tasks without a row never appear. On 2026-12-11 Plan showed "In progress 0"
while Bug #619 (P1, E8) was being worked on. Plan should show what is really happening: an item with an open pull
request is In review, and an item that is claimed (assignee) or has a work branch is In progress, whatever its row
says. This is the rule Jira uses (core ADR-0109, FR-65). Locally, an item whose worker runs says so.

## Clarifications

### Session 2026-12-11 (af-grilling; the coordinator session answered as PO proxy while the maintainer was away)

- Q: Where does the state rule live? → A: In one module that both the tracker bot and the dashboard collector use,
  managed into products beside the bot. It returns a neutral phase: done (with a resolution), ready for deployment,
  in review, in progress, or the row's default. The bot maps the phase to Jira's state names. The move preserves
  behaviour: the bot's existing tests pass unchanged.
- Q: Which board states? → A: The computed state uses the roadmap row words plus `in-review`. Jira's states map to
  board states as follows: Approved Backlog → planned, To Do → ready, In Progress → in-progress,
  In Review → in-review, Ready for Deployment → done, Done → done. Won't Do and Duplicate map to dropped, shown in
  Done as today. Ready for Deployment gets no signal of its own. A test over shared fixtures checks, through this
  mapping, that Jira and Plan agree.
- Q: What does the contract carry? → A: An item's `state` becomes the computed state, and its `row_state` keeps the
  row's word. Overview's stage progress and the Graph's statuses then show the computed state without a code change;
  the pull request says so plainly. The change is additive in schema 2, without a version bump.
- Q: Where do the signals live? → A: On the issues list of spec 620, keyed by issue number. Each listed issue gains
  `state`, computed as an item of its own (the Bug rule, default ready), and `signals`: the claim's logins, the work
  branch, the open pull requests, a stale claim, and the running session. A row's card reads its issue's signals.
- Q: Which items without a row appear? → A: Every open Bug or Task issue without a roadmap row gets its own card. This
  holds even when spec 620 makes a row item its owner (a Bug that is a sub-issue of US-18). Closed issues without a
  row, intake issues and Epics never get a card.
- Q: In which horizon? → A: Its epic's row horizon, through spec 620's epic chain. Without an epic, or under an epic
  without a row, it goes to Now.
- Q: What is the default of a Task without a row? → A: ready (Jira's To Do), like a Bug. The bot does not project
  Tasks without a row, so the agreement test covers rows and Bugs.
- Q: What does the "Current epic" line show? → A: Every epic whose computed state is in-progress, in roadmap order.
  With none, it shows the first epic of Now, as today.
- Q: What does the live layer do (published snapshot of a public repository, FR-54)? → A: Each read adds one
  request for the repository's open issues (the first 100) to learn their assignees, and the budget of a refresh
  counts it. The browser recomputes each state with the same rule. It uses the live pull requests and live claims,
  and takes the branches, row states and Done facts from the snapshot. An issue that the snapshot shows open but an
  uncut live list no longer holds shows in the done column until the next snapshot. Beyond 100 open issues, the
  rest keep the snapshot's claims. Branches are never re-read live. CR-031 amends FR-54.
- Q: Where does the local mode read its facts? → A: Claims come from the open-issue read, which refreshes at most
  once a minute and now asks for the assignees too. Branches come from git, as the bot reads them: local branches
  and the origin's. A closed issue's state and reason come from the read of all issues, which refreshes every ten
  minutes. No new GitHub request is added.
- Q: When is a session "running"? → A: Locally only. A worktree of the repository whose git directory holds
  af-orchestrate's brief and no report has a running session for the issue the brief's heading names
  (`# Brief: <ID> #<issue> …`). A snapshot never shows one. A worker resumed after a report cannot be detected.
- Q: Where does the stale claim come from? → A: From the status document's consistency warnings (`stale-claim`,
  subject `#N`). No extra read.
- Q: Which records? → A: ADR-0117, proposed: one state rule for the tracker and the dashboard. CR-031, proposed, on
  FR-33 (the In review column, live states, Bugs and Tasks without a row, the local session) and FR-54 (the
  open-issue read on refresh). The FR text changes only after acceptance.
- Q: How does the board look? → A: As the maintainer's notes on #622 of 2026-12-11 say, under ADR-0113's colour
  budget:
  - a column In review;
  - a state dot and a count pill in each column header;
  - one status line per card, with the info dot ("in review · checks running", pulsing while checks are pending)
    and the claimant "@login";
  - a warning tint only for a stale claim;
  - "session running" with a pulse, locally.

  Implementation (review round 1, 2026-12-12): the dashboard's lint forbids pulse classes in product code and rule
  E10 gives a status colour only to `StatusBadge`. So the dots are status badges: the column's name in its tone, and
  on each card the reason ("checks failing", "claimed", "session running", …) followed by the details. The pulse is
  the catalogue's `Spinner`, shown while checks or a session run and never under reduced motion. The warning tint is
  the tinted "claim stale" badge (ADR-0113).

## User Scenarios & Testing *(mandatory)*

### User Story 1 - See the real state of each roadmap item (Priority: P1)

The maintainer opens Plan and sees each roadmap item in the column of its live state, computed by the rule Jira
uses:
- an item with an open pull request (a draft too) sits in In review;
- an item whose issue is claimed or has a work branch sits in In progress, whatever its row says;
- after the merge, the item is Done.

Each card carries one status line that says why it sits there.

**Why this priority**: This is the defect of 2026-12-11. Plan showed no work in progress while work was under way,
and it disagreed with Jira.

**Independent Test**: Build the dashboard document from a GitHub where a `planned` row's issue is assigned to
`@alice`. Its card shows in In progress with "claimed @alice". Add an open pull request: In review. Close the
issue after a merge: Done.

**Acceptance Scenarios**:

1. **Given** a `planned` row whose issue is assigned to @alice, **When** Plan opens, **Then** its card sits in
   In progress with the line "claimed @alice".
2. **Given** that item with an open pull request, **When** Plan opens, **Then** its card sits in In review with the
   status line naming the pull request's CI state ("checks …"). A spinner leads the line while checks are pending,
   except under reduced motion.
3. **Given** that pull request merged and the issue closed, **When** Plan opens, **Then** the card sits in Done.
4. **Given** a row whose issue has a work branch `<type>/<N>-…` but no assignee, **When** Plan opens, **Then** its
   card sits in In progress with the branch named.
5. **Given** a `dropped` row, or a closed issue whose reason is "not planned" or "duplicate", **When** Plan opens,
   **Then** the card sits in Done with the state dropped, as today.
6. **Given** a row `done` whose issue is still open with no pull request and no claim, **When** Plan opens,
   **Then** it sits in In progress, as Jira shows it.
7. **Given** a claim that the status document reports as `stale-claim`, **When** Plan opens, **Then** that card
   carries the tinted warning badge "claim stale".

---

### User Story 2 - Bugs and Tasks without a row appear (Priority: P1)

Open Bugs and Tasks that have no roadmap row appear on Plan with their live state, each in the horizon of its epic.

**Why this priority**: Bug #619 was the work under way that Plan did not show at all.

**Independent Test**: Open a Bug without a row whose GitHub parent is E8's issue, and assign it. It appears in E8's
horizon, in In progress, with its claimant.

**Acceptance Scenarios**:

1. **Given** an open Bug without a row under E8, **When** Plan shows E8's horizon, **Then** the Bug appears there as
   `#<n>` with its title and live state.
2. **Given** an open Task without a row and without an epic, **When** Plan opens on Now, **Then** it appears in Now.
3. **Given** an unclaimed open Bug without a pull request or branch, **When** Plan opens, **Then** it sits in Ready.
4. **Given** an open Bug that is a sub-issue of US-18 without a row, **When** Plan opens, **Then** it has its own
   card, apart from US-18's.
5. **Given** a closed Bug without a row, an intake issue, or an Epic issue, **When** Plan opens, **Then** none of
   them has a card.

---

### User Story 3 - Jira and Plan agree (Priority: P1)

For the same snapshot of GitHub and git, Plan's column for every roadmap item and every Bug matches the board
column of the Jira state the bot computes.

**Why this priority**: The maintainer reads both. Two rules would drift, which is exactly the defect.

**Independent Test**: Over a set of shared fixtures, compute the bot's Jira state and Plan's state for each item.
Each pair agrees through the mapping of the Clarifications.

**Acceptance Scenarios**:

1. **Given** the shared fixtures, **When** the bot's rule and the dashboard's rule run, **Then** every roadmap item
   and Bug gets the same board column.
2. **Given** the same fixtures, **When** the browser's port of the rule runs, **Then** it gives the same states as
   the collector's.
3. **Given** the move of the rule out of the bot, **When** the bot's existing tests run, **Then** they pass
   unchanged.

---

### User Story 4 - The published dashboard re-reads claims and pull requests (Priority: P2)

On the published snapshot of a public repository, "Refresh" re-reads the open pull requests and the open issues'
assignees, and Plan's states follow.

**Why this priority**: The snapshot changes only on pushes and pull request events, while a claim happens at any
time.

**Independent Test**: Load a snapshot where US-18 is `ready` and unclaimed. Refresh against a live answer in which
its issue is assigned: US-18 moves to In progress.

**Acceptance Scenarios**:

1. **Given** a snapshot and a live read where an item's issue is now assigned, **When** the refresh ends, **Then**
   the item sits in In progress with its claimant.
2. **Given** a live pull request of an item, **When** the refresh ends, **Then** the item sits in In review.
3. **Given** an issue the snapshot shows open but an uncut live open-issue list no longer holds, **When** the
   refresh ends, **Then** the item sits in Done until the next snapshot.
4. **Given** a refresh, **When** the request budget is computed, **Then** it counts one more request for the open
   issues. If the remaining limit does not cover the refresh, no request is sent, as today.

---

### User Story 5 - Locally, a running worker says so (Priority: P3)

In the local dashboard, an item whose af-orchestrate worker runs shows "session running" with a spinner.

**Why this priority**: It helps the lead see what runs in the background. It is local only and secondary.

**Independent Test**: Create a worktree whose git directory holds `af-brief.md` for `#622` and no `af-report.md`.
US-55's card shows "session running". Add `af-report.md`: the line goes away.

**Acceptance Scenarios**:

1. **Given** a worktree with a brief for issue N and no report, **When** the local dashboard is built, **Then**
   issue N's card shows "session running".
2. **Given** the same worktree with a report, **When** the dashboard is built, **Then** no session shows.
3. **Given** any CI snapshot, **When** it is built, **Then** no card shows "session running".

---

### Edge Cases

- No GitHub (offline, `gh` missing): the state falls back to the rule over what is known. With no claims, pull
  requests or issue states, that is the row's state, plus a local branch. No card claims to be live.
- An issue named by two pull requests, one open: In review.
- A closed pull request that was not merged: it no longer counts. The claim or branch decides.
- An intake issue's assignee is the intake claim, never a claim of work (ADR-0080).
- An Epic row: its computed state follows the same rule. An epic whose items are all Done is Done.
- More than 100 open issues on the live read: the issues past the page keep the snapshot's claims.
- A brief whose heading names no issue: no session is shown.
- An item without an issue: only its row decides, as today.

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: One rule MUST decide an item's state for both the tracker bot and the dashboard, in this order:
  1. the Done rules (a dropped row; a Task or Epic row done; a closed issue with its reason);
  2. an open pull request, a draft too (in review);
  3. a claim (at least one assignee; an intake issue's assignee never counts) or a work branch `<type>/<N>-…`
     (in progress);
  4. otherwise the row's state.

  A Bug's default is ready. An Epic is done when all its items are done.
- **FR-002**: Moving the rule out of the bot MUST NOT change any state the bot computes. Its existing tests pass
  unchanged.
- **FR-003**: The dashboard document MUST give each roadmap item its computed `state` and its `row_state`.
- **FR-004**: Each issue in the document's issues list MUST carry its computed state as an item of its own and its
  signals:
  - the claim's logins;
  - the work branch;
  - the open pull requests;
  - whether the claim is stale (from the status document's `stale-claim` warnings);
  - locally, whether a worker session runs.
- **FR-005**: Plan MUST show five columns: Planned, Ready, In progress, In review, Done. Each column header has a
  state mark (a status badge with the column's name in its tone) and a count pill.
- **FR-006**: Each card MUST show one status line from its signals:
  - in review, with the CI state of its pull request (a spinner while checks are pending);
  - the claimant(s) "@login" or the work branch;
  - "session running" with a spinner (local only).

  The line names the reason for the card's column first:
  - in review: the pull request and its checks;
  - in progress: "session running" when a session runs, else the claim, else the branch.

  It then adds the claimant(s) when the reason is not the claim. Cards in Planned, Ready and Done without a signal
  have no status line. A card whose claim is stale MUST carry the warning tint and say so: a tinted warning badge
  "claim stale". Only the colour budget's exceptions are tinted (ADR-0113): this badge, failing checks and the
  states the budget marks (`needs-clarification`). The reason is a status badge (rule E10); the
  spinner is never shown under reduced motion (ADR-0036).
- **FR-007**: Plan MUST show every open Bug or Task issue without a roadmap row as its own card, labelled `#<n>`
  with its title. The card sits in its epic's row horizon, or in Now without one. Closed issues, intake issues and
  Epics get no card.
- **FR-008**: The "Current epic" line MUST list every epic whose computed state is in-progress, in roadmap order. When
  none is, it MUST show the first epic of Now.
- **FR-009**: On the published snapshot of a public repository, each live read MUST also read the first page (100)
  of open issues with their assignees. The refresh budget MUST count that request. The browser MUST recompute each
  state with a port of the rule from the live pull requests and claims and from the snapshot's branches, row states
  and Done facts. An issue no longer in an uncut live open list MUST sit in Done until the next snapshot.
- **FR-010**: The collector's port and the browser's port MUST give the same states over shared fixtures. Every
  roadmap item and Bug MUST get the same board column from the bot's Jira state and from the dashboard's state.
- **FR-011**: "Session running" MUST be shown only in the local mode. It applies to an issue whose worktree holds a
  brief and no report.
- **FR-012**: The local mode MUST NOT add a GitHub request: claims, closed-issue facts and branches come from the
  reads it already makes and from git.

### Key Entities

- **Phase**: the neutral result of the rule. Either done (with a resolution: done, won't do, duplicate), or ready
  for deployment, in review, in progress, or none (the row's default applies).
- **Item state**: the board word of a roadmap item or an issue: planned, ready, in-progress, in-review, done,
  dropped, deferred, needs-clarification.
- **Signals**: why an issue is in its state: claim logins, work branch, open pull requests, stale claim, session.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: For every fixture of the shared set, the bot's and the dashboard's columns agree for 100% of items.
- **SC-002**: An assignment shows on the published Plan after one Refresh, and on the local Plan within a minute,
  with no new request in the local mode.
- **SC-003**: Every open Bug or Task without a row appears on Plan, in its epic's horizon.
- **SC-004**: The bot's existing test suite passes unchanged after the move.

## Assumptions

- Spec 620 (T-95, #620) has merged: its issues list with each issue's item and epic exists.
- The status document already carries the `stale-claim` warnings when it reads GitHub. Without them, no claim is
  stale.
- Snapshots keep being built on pushes and pull request events (FR-33). No issue-event trigger is added.

## Sources *(mandatory)*

**Jira**: –

| Source | Reference | Used for |
|---|---|---|
| #622 | issue body and the maintainer's comments of 2026-12-11 | scope, acceptance criteria, the board's look |
| FR-33 | accepted | the dashboard contract and Plan |
| FR-54 | implemented | the live read and its budget |
| FR-65 | implemented | the In Progress rule of the claim and the work branch |
| ADR-0062 | accepted | the dashboard contract computes, the app renders |
| ADR-0084 | accepted | the live source of the published dashboard |
| ADR-0097 | accepted | the contract computes from git and GitHub |
| ADR-0109 | accepted | the claim rule |
| ADR-0113 | accepted | the colour budget: a tint only for exceptions |
| ADR-0117 | proposed with this change | one state rule for the tracker and the dashboard |
| CR-031 | proposed with this change | the amendment of FR-33 and FR-54 |
| #620 | spec 620, data-model.md | the issues list with each issue's owning item and epic |
| US-55 | docs/roadmap.md | the roadmap row |
