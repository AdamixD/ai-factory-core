# Feature Specification: `tracker-sync` projection, modes `project` and `full` (#429)

**Feature Branch**: `feat/429-tracker-sync-projection`

**Created**: 2026-12-09

**Status**: Draft

**Input**: User Story #429, roadmap item US-36 of epic E8 (#414): `tracker-sync` projects `develop`
and `main` into the Jira project in the modes `project` and `full` – one ticket per `E`, `US-` and
`T-` roadmap row and per Bug issue, registered with its Ref in the call that creates it, kept in
the state the repository computes, and corrected with a fuse when a person moves it (FR-49,
ADR-0079, ADR-0081). It builds on the foundation of US-35 (#424, #427): the profile, the gateway
client with a dry-run, mode `bootstrap`, the fake Jira with the pinned OpenAPI extract and the
managed workflow.

## Clarifications

### Session 2026-12-09 (feature grilling, `af-grilling`; the maintainer answered every question)

- Q: Where does the bot read the repository's state? → A: issues (their type, state and
  `state_reason`) and pull requests from the GitHub REST API with the workflow's token (read
  access to issues and pull requests); the roadmap rows from `docs/roadmap.md` of `develop` (read
  from the git history, so a run after a push to `main` sees the same rows as one after `develop`);
  ancestry of `main` and `develop`, the branches and the release tags from the local git history
  (the workflow checks out the full history). Standard library only, as in US-35.
- Q: How do `project` and `full` differ? → A: the register keeps, per Ref, the ticket key and the
  last state the bot set. `project` computes every state from the repository and writes to Jira
  only where the computed state (or summary, or fixVersion) differs from the register, and creates
  the missing tickets. `full` also reads every registered ticket from Jira, corrects manual moves
  with the fuse, and checks label ownership and uniqueness. (The maintainer first chose "the refs a
  push touched"; the register difference gives the same effect, also catches an issue closed
  without a push, and does not depend on commit messages – accepted.)
- Q: Which existing rows and issues get a ticket at the first run? → A: everything: every `E`,
  `US-` and `T-` row of the roadmap, the Done section included, and every Bug issue, open or
  closed. The projection is a pure function of the repository; only the first run is heavy. The
  register is split over several keys when one would pass Jira's 32 KB property limit.
- Q: The states outside the Done rule? → A: a row `planned` or `deferred` → Approved Backlog,
  `ready` → To Do, `in-progress` → In Progress, an open pull request of its issue → In Review,
  `done` or `dropped` → the Done rule. A Bug issue open → To Do, with a branch `<type>/N-…` → In
  Progress, with an open pull request → In Review, closed → the Done rule. An Epic follows its `E`
  row, Done by ADR-0081. A reopened issue moves its ticket back unless the bot already set Done
  (Done is monotonic).
- Q: Which ticket fields does the bot own after creation? → A: the summary (`<ID> <item>` for a
  row, `#N <title>` for a Bug issue; updated when the repository changes it), the repository label
  and the state; the description is written only at creation, so people may edit it and comment;
  a fixVersion is only added.
- Q: Where are alarms recorded? → A: in the run's report: error annotations, the job summary and a
  JSON report kept as the workflow artifact `tracker-sync-report`; a run with an alarm ends with
  exit code 1 (a red run, GitHub's failure notification). The bot writes only to Jira. Each run
  derives the complete list of current alarms from durable facts (the correction times in the
  ticket property, the register, the labels), so the latest run always shows every open alarm;
  the router reads it in US-38.
- Q: Which pull requests belong to issue N? → A: those from a branch `<type>/N-…` and those whose
  description holds any GitHub closing keyword with `#N` (close, closes, closed, fix, fixes, fixed,
  resolve, resolves, resolved).
- Q: How is a fixVersion matched? → A: the earliest `v*` tag that contains the merge commit of the
  issue's last pull request; the Jira version named exactly like the tag (`v0.4.0`) or, when none,
  without the leading `v` (`0.4.0`); added when the ticket is Done with code; no such version → no
  change and no alarm. The bot never creates a version.

### Session 2026-12-09 (`/speckit-clarify`)

- Q: What does the bot do when a registered ticket was deleted in Jira (it answers 404)? → A: an
  alarm in every run, without re-creating the ticket: a deletion is a person's decision; the
  register entry stays until a chat flow removes the registration (US-37, US-40), so there is no
  create–delete loop.

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Every piece of planned work and every Bug has one ticket in Jira (Priority: P1)

The maintainer turns the overlay on for a repository. The next run of the bot creates one ticket
per `E`, `US-` and `T-` row of the roadmap and per Bug issue: an Epic, a Story, a Task or a Bug,
with the repository label, a summary taken from the repository, a short description pointing to
its Ref, and the registration (the repository and the Ref) written in the same call that creates
it. The Ref is attached as a remote link to the GitHub object. The bot records the mapping in the
register of the platform account. A later run creates tickets only for new rows and new Bug
issues, and never a second ticket for the same Ref – also after a run that was interrupted
between any two calls.

**Why this priority**: without registered tickets there is nothing to keep in state; duplicates
are the first thing ADR-0079 forbids.

**Independent Test**: run `project` against the fake Jira with a roadmap and issues of a sample
repository; then interrupt a run after each write in turn and run again: one ticket per Ref.

**Acceptance Scenarios**:

1. **Given** a roadmap with rows `E1`, `US-01`, `T-01` and a Bug issue #7, **When** the bot runs
   for the first time, **Then** it creates an Epic, a Story, a Task and a Bug, each with the
   repository label and the property `ai-factory` (repository, Ref) in the creating call, each with
   a remote link to its Ref, and the register maps the four Refs to their keys.
2. **Given** a run that stopped after a ticket was created but before the register was written,
   **When** the bot runs again, **Then** it finds the ticket by its label and registration, adds it
   to the register and creates no second ticket.
3. **Given** a run that stopped before the remote link was written, **When** the bot runs again,
   **Then** it writes the remote link once (a remote link with the same global id replaces, never
   duplicates).
4. **Given** a row whose item text changed, **When** the bot runs, **Then** the ticket's summary
   changes and its description does not.
5. **Given** a dry-run, **When** the bot runs, **Then** it reads Jira and GitHub, sends no write and
   lists every write it would make.

---

### User Story 2 - A ticket shows the state the repository computes, and Done comes only from the repository (Priority: P1)

A contributor works on an item: the row becomes `ready`, then `in-progress`, the issue gets a
branch and a pull request, the pull request merges into `develop`, the release reaches `main`. The
ticket follows: To Do, In Progress, In Review, Ready for Deployment, Done with the resolution Done
and the release's fixVersion when Jira has it. A dropped row ends Done (Won't Do), an issue closed
as not planned Done (Won't Do), a duplicate Done (Duplicate). A hotfix, an issue with several pull
requests and a revert follow the same rule.

**Why this priority**: the state is what people read in Jira; a false Done is the failure the
overlay exists to prevent.

**Independent Test**: drive the sample repository through the states (a temporary git repository
and a fake GitHub) and run `project` after each change; compare each ticket's state, resolution and
fixVersion.

**Acceptance Scenarios**:

1. **Given** issue N closed as completed and its last merged pull request only on `develop`, after
   the first release, **When** the bot runs, **Then** the ticket is in Ready for Deployment.
2. **Given** the same issue after the release merge to `main`, **When** the bot runs, **Then** the
   ticket is Done with the resolution Done, and the fixVersion of the first tag that contains the
   merge commit is added when Jira has a version of that name.
3. **Given** a repository without a release tag, **When** issue N closes as completed, **Then** the
   ticket is Done.
4. **Given** a hotfix: issue N's last pull request merged into `main`, **When** the bot runs,
   **Then** the ticket is Done.
5. **Given** issue N with two merged pull requests, the later one only on `develop`, **When** the
   bot runs, **Then** the ticket is Ready for Deployment, not Done.
6. **Given** issue N reopened after a revert, while its ticket was Ready for Deployment, **When**
   the bot runs, **Then** the ticket moves back to the state of an open issue; a ticket the bot
   already set Done stays Done.
7. **Given** a `dropped` row, an issue closed as `not_planned` and one closed as `duplicate`,
   **When** the bot runs, **Then** the tickets are Done with Won't Do, Won't Do and Duplicate; when
   the transition to Done takes no resolution, the reason is written in a comment.
8. **Given** a `T-` row `done`, **Then** its ticket is Done; **given** an `E` row whose items'
   tickets are all Done, or an `E` row `done`, **Then** the Epic is Done.

---

### User Story 3 - A manual move is corrected, and a tug of war stops with an alarm (Priority: P2)

A person drags a registered ticket to another state, or clicks Done. The next run of `full` (or of
`project` when it writes to that ticket) moves the ticket back to the computed state through the
available transitions and comments on the first correction. When the bot would correct the same
ticket a third time within 7 days, it stops correcting it and raises an alarm instead; after 7
days it corrects again. When no path of transitions leads to the computed state, or leaving Done
leaves a resolution behind, the bot raises an alarm.

**Why this priority**: ADR-0081 makes Jira return to the repository's truth; the fuse prevents a
loop with a person or a Jira rule.

**Independent Test**: on the fake Jira, move a ticket by hand between runs three times within 7
days of fake time, then let the time pass.

**Acceptance Scenarios**:

1. **Given** a ticket moved by hand from In Progress to Done, **When** `full` runs, **Then** the
   ticket is back in In Progress and has one comment explaining the correction.
2. **Given** two corrections of a ticket within the last 7 days, **When** a third would be needed,
   **Then** the bot leaves the ticket, and the run reports an alarm and ends with exit code 1; every
   later run repeats the alarm until 7 days have passed since the earlier correction.
3. **Given** a computed state that no chain of available transitions reaches, **When** the bot
   runs, **Then** it raises an alarm naming the ticket, the current and the computed state.

---

### User Story 4 - The label belongs to the bot and to one repository (Priority: P2)

A person removes the repository label from a registered ticket or replaces it; the bot puts it
back and comments once. The maintainer changes `jira.label`; the bot replaces the old label with
the new one on its tickets. A ticket that carries the label but is registered to another
repository raises an alarm and is never written.

**Why this priority**: the label is how people and the intake gate (US-37) find a repository's
tickets; JQL by label is only a filter, so its ownership must hold.

**Independent Test**: on the fake Jira, remove the label, change `jira.label`, and label a ticket
registered to another repository; run `full`.

**Acceptance Scenarios**:

1. **Given** a registered ticket without the label, **When** `full` runs, **Then** the label is back
   and the ticket has one comment; a second removal restores it without a second comment.
2. **Given** `jira.label` changed from `af-old` to `af-new`, **When** the bot runs, **Then** every
   registered ticket carries `af-new` and not `af-old`, and the register records `af-new`.
3. **Given** a ticket with the label whose registration names another repository, **When** the bot
   runs, **Then** it raises an alarm and writes nothing to that ticket.
4. **Given** a ticket with the label and no registration, **When** the bot runs, **Then** it leaves
   the ticket alone (an intake candidate of US-37) and reports their number.

---

### User Story 5 - The run report shows what happened and every open alarm (Priority: P3)

The maintainer opens a run of the workflow: the summary lists the tickets created, moved,
corrected and left alone, the alarms, and in a dry-run the writes that would be made; the JSON
report is kept as an artifact for the router (US-38).

**Why this priority**: alarms are useless if nobody sees them; the router of US-38 needs a stable
report to read.

**Independent Test**: run the bot with `--json` and with a job-summary file against scenarios with
and without alarms.

**Acceptance Scenarios**:

1. **Given** a run without alarms, **Then** it ends with exit code 0 and its report lists the
   writes made.
2. **Given** an alarm, **Then** the run prints an error annotation per alarm, lists it in the
   summary and the JSON report, and ends with exit code 1.
3. **Given** the workflow, **Then** the JSON report is uploaded as the artifact
   `tracker-sync-report`, also when the run fails.

### Edge Cases

- A row without an issue: its state comes from the row alone; `done` → Done.
- A `US-` row `done` whose issue is still open: the issue decides (not closed → the state of an
  open issue); an `E` or `T-` row `done` is Done whatever its issue (Done without code, ADR-0081).
- An issue closed as completed with no merged pull request: Done (nothing to deploy).
- A roadmap ID that appears twice, or a row removed from the roadmap: the duplicate is reported and
  skipped; a removed row's ticket is left as it is and reported (no write).
- A registered ticket deleted in Jira (or no longer visible): an alarm in every run; the bot keeps
  the register entry and creates no new ticket for the Ref (removing a registration is a chat flow
  of US-37 and US-40).
- A register over the 32 KB limit of a property: split over further keys of the same repository.
- Jira answers 429 or 5xx: the bounded retries of US-35; a failure after them stops the run with
  exit code 2, and the next run continues where it stopped (every step is idempotent).
- A token without access to GitHub, or GitHub unreachable: exit code 2 before any write to Jira.
- `external-tracker: none`: no call to Jira or GitHub, as in US-35.

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: Modes `project` and `full` MUST read the repository's state: the `E`, `US-` and `T-`
  rows of `docs/roadmap.md` on `develop` (ID, item, state, issue, and the Epic each item
  follows), the issues (number, title, type, state, `state_reason`), the pull requests (head
  branch, description, state, merge time and merge commit), the branches, the ancestry of `main` and `develop` and the `v*`
  tags; with any of it unreadable they MUST stop with exit code 2 before writing to Jira.
- **FR-002**: The bot MUST create one ticket per `E`, `US-` and `T-` row (Epic, Story, Task) and per
  Bug issue (Bug), every row and every Bug issue whatever its state; the creating call MUST carry
  the repository label, the summary, a description naming the Ref, and the ticket property
  `ai-factory` with the repository and the Ref.
- **FR-003**: The bot MUST attach the Ref to each ticket as a remote link with a global id derived
  from the Ref, so that writing it again never adds a second link; it MUST NOT use the Parent field.
- **FR-004**: The bot MUST keep the register as a property of the platform account, one key per
  repository (split over further keys when one would pass 32 KB), mapping each Ref to its ticket
  key, the last state the bot set, the summary it set and the fixVersion it added, and the label in
  use.
- **FR-005**: Before creating a ticket the bot MUST reconcile the register with the tickets that
  carry the repository label and its registration, so that no run – also after an interruption at
  any step – creates a second ticket for a Ref.
- **FR-006**: The bot MUST compute each Ref's state by the table of the Clarifications and the Done
  rule of ADR-0081: Done with code (issue closed as completed and its last merged pull request an
  ancestor of `main`), Ready for Deployment (that pull request only on `develop`, after the first
  `v*` tag), Done when the issue closes before the first tag, Done without code (`T-` row `done`,
  an Epic whose items are all Done or whose row is `done`, an issue closed as completed without a
  pull request), Won't Do for `dropped` and `not_planned`, Duplicate for `duplicate`; a Ref whose
  ticket the bot set Done MUST stay Done.
- **FR-007**: The bot MUST move a ticket to its computed state through the available transitions,
  in several steps if needed, setting the resolution from GitHub's `state_reason` (completed → Done,
  `not_planned` → Won't Do, `duplicate` → Duplicate) when the transition to Done takes one, and
  writing the reason in a comment otherwise.
- **FR-008**: The bot MUST add the fixVersion of a ticket that is Done with code: the Jira version
  named like the earliest `v*` tag containing the merge commit of the issue's last pull request,
  or that name without the leading `v`; it MUST NOT create a version, remove one, or raise an alarm
  when none exists.
- **FR-009**: The bot MUST update the summary when the repository's title or item text changes, and
  MUST NOT change the description after creation.
- **FR-010**: Mode `project` MUST write only to the tickets whose computed state, summary or
  fixVersion differs from the register, and create the missing ones; mode `full` MUST in addition
  read every registered ticket from Jira and apply FR-011 to FR-013.
- **FR-011**: When a registered ticket's state differs from both the computed state and the state
  the bot last set, the bot MUST correct it (FR-007) and comment on the first correction of a 7-day
  window; IF the
  ticket was corrected twice within the last 7 days THEN the bot MUST leave it and raise an alarm
  (the fuse); with no path of transitions, or a resolution left after leaving Done, it MUST raise
  an alarm. The correction times MUST be kept in the ticket property `ai-factory`. A registered
  ticket that Jira no longer returns MUST raise an alarm and MUST NOT be re-created.
- **FR-012**: The bot MUST restore the repository label on a registered ticket that lacks it and
  comment once per ticket; when `jira.label` differs from the label in the register, it MUST
  replace the old label with the new one on every registered ticket.
- **FR-013**: The bot MUST raise an alarm for a ticket that carries the repository label and is
  registered to another repository, and MUST NOT write to it; tickets with the label and no
  registration MUST be left alone and counted.
- **FR-014**: In a dry-run the bot MUST send no write to Jira and MUST list each write it would make
  (for a ticket it would create, also the state it would set).
- **FR-015**: Every run MUST report the writes made (or planned), the warnings and the alarms as
  text or JSON and in the job summary, print an error annotation per alarm in a workflow, write the
  JSON report to a file the workflow uploads as the artifact `tracker-sync-report`, and end with
  exit code 1 when an alarm is open, 2 on a configuration or connection error, 0 otherwise.
- **FR-016**: Every Jira request of the projection MUST be an operation of the pinned OpenAPI
  extract; the extract MUST be refreshed from the same upstream file (its pin recorded) for the
  operations the projection adds, and the fake Jira MUST serve them with the trial project's
  workflow.
- **FR-017**: The managed workflow's Jira job MUST check out the full history and get read access
  to issues and pull requests; CI and the merge train MUST still make no call to Jira.

### Key Entities

- **Ref**: the GitHub object a ticket mirrors: `<owner>/<repo>/<ID>` for a roadmap row,
  `<owner>/<repo>#<N>` for a Bug issue.
- **Ticket property `ai-factory`**: on each ticket the bot creates: the repository, the Ref, the
  times of its corrections, whether the label comment was written, and the last state the bot set.
- **Register**: a property of the platform account per repository (several keys when large): the
  label in use and, per Ref, the ticket key, the last state set, the summary's fingerprint and the
  fixVersion added.
- **Computed state**: one of the 10 states of ADR-0081 and, for Done, a resolution and possibly a
  fixVersion.
- **Alarm**: a condition that needs a person (fuse, no path, a resolution left after Done, a foreign
  label, a registered ticket deleted in Jira); derived anew in every run.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: For a sample repository with every row state and every issue outcome, one run gives
  exactly one ticket per row and per Bug issue, each in the state of the Clarifications' table.
- **SC-002**: A run interrupted after each of its writes in turn, followed by a complete run, never
  yields a second ticket for any Ref.
- **SC-003**: The seven scenarios of ADR-0081's Confirmation (ordinary work, a hotfix, several pull
  requests, a revert, a `dropped` row, a manual Done, a correction loop) end in the expected state
  and resolution.
- **SC-004**: A second `project` run without changes in the repository sends no write to Jira.
- **SC-005**: Every request the bot makes in the tests is an operation of the pinned OpenAPI, and
  every answer of the fake matches the pinned response schemas.

## Assumptions

- The Jira project passed `bootstrap` (US-35): the 10 states, the types, the permissions, the
  resolutions; a missing state surfaces as a "no path" alarm.
- Whether leaving Done clears the resolution depends on the project's workflow, which the bot
  cannot read; it reads the ticket back after the move and raises an alarm when a resolution
  remains.
- The `type` field of the GitHub REST issue answers names the issue type (ADR-0043); an issue
  without the type Bug is not projected (intake issues and their link "relates to" are US-37).
- The GitHub side has no pinned contract in this item: a fake GitHub serves the REST answers the
  bot reads, shaped like GitHub's documented responses.
- Turning the overlay on for core itself (project AFC, label `af-core`) and the trial (T-50) are
  separate steps; this item runs only against the fake Jira.
- "Not this product" (removing a registration) belongs to the chat flows of US-37 and US-40.

## Sources *(mandatory)*

| Source | Reference | Used for |
|---|---|---|
| #429 | User Story, 2026-12-09 | scope, acceptance |
| US-36 | `docs/roadmap.md`, epic E8 (#414) | the roadmap item |
| FR-49 | `docs/requirements/requirements.md`, accepted | one ticket per row and Bug issue, registration in the creating call, the Done rule, corrections with the fuse |
| ADR-0079 | accepted 2026-12-09, "Repository label", "Ref", "Registration" | the property `ai-factory`, the register, the remote link, label ownership and uniqueness, no Parent field |
| ADR-0081 | accepted 2026-12-09 | the states, Done with and without code, resolutions, fixVersion, corrections and the fuse, the Confirmation scenarios |
| ADR-0078 | accepted 2026-12-09 | the one writer, ordinary permissions, the workflow, the contract test |
| ADR-0043 | accepted | issue types (Bug) |
| ADR-0074 | accepted | the breaking-change self-assessment |
| #424 | US-35, `scripts/tracker_sync.py`, spec 424 | the foundation this item builds on |
| https://developer.atlassian.com/cloud/jira/platform/swagger-v3.v3.json | fetched 2026-12-09, sha256 `eee1376c7ae4bc574f6281305a86394d7cf5c2a65c04d5d7e619ca9e6f5fd1ef` | the pinned Jira Cloud REST OpenAPI (unchanged upstream) |
| Feature grilling | maintainer, 2026-12-09 (Clarifications) | GitHub source, `project` vs `full`, backfill, state table, owned fields, alarms, pull requests of an issue, fixVersion matching |
