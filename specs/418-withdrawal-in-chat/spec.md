# Feature Specification: Withdrawal of work in the chat, with checks in af-pr and af-merge (#418)

**Feature Branch**: `feat/418-withdrawal-in-chat`

**Created**: 2026-12-09

**Status**: Draft

**Input**: Roadmap item US-40 (issue #418, epic E8 #414). ADR-0082 decides that work is withdrawn in
the chat with the agent: the router (`af-factory`) recognises "withdraw" for a Jira ticket, an issue
or a roadmap row; the agent asks for the reason, shows the consequences and acts on a confirmation;
the pull requests close first, then the issue (`not_planned`) or the row (`dropped`); code merged
into `develop` wins over a withdrawal; and `af-pr` and `af-merge` refuse withdrawn work, which stops a
parallel session finishing a pull request. FR-51 states it. The rule holds with or without Jira; with
Jira the bot projects the result as Done (Won't Do) (ADR-0081, US-36).

## Clarifications

### Session 2026-12-09 (feature grilling with the maintainer)

- Q: How do `af-pr` and `af-merge` read "withdrawn"? → A: One deterministic rule in a shared
  module: `scripts/factory_status.py` raises a gate `withdrawn` (blocks `pr` and `merge`), `af-pr`
  stops on it in its first step, and `scripts/merge-pr.sh` refuses (exit 1) before it updates the
  branch. A parallel session is stopped even when its agent skips the skill text.
- Q: Which signals make work withdrawn? → A: Any of: the branch's issue is closed as `not_planned`;
  its roadmap row is `dropped` on `origin/develop` (not the branch's own copy, which a parallel
  session has not updated); a comment on the issue carries the withdrawal marker (a reopened issue
  stays withdrawn); the same three for the intake issue named by the first line `From #N` of the
  issue's body (FR-52).
- Q: Who carries out a withdrawal's GitHub steps? → A: A script `scripts/withdraw.py`: without
  `--yes` it prints the consequences (pull requests to close, issues to close, rows to drop) and
  refuses when the work is merged into `develop` or the `gh` user lacks write access; with `--yes`
  it closes the pull requests first, then the issue as `not_planned`, each with the record. The
  skills call it; the `dropped` row goes through `af-roadmap`'s small roadmap pull request merged
  through `af-merge`.
- Q: What does the withdrawal record look like? → A: A comment whose first line is
  `Withdrawn by @<login> (on behalf of <Y>): <reason>` and which carries the hidden marker
  `<!-- af-withdrawn -->`; the rule reads only the marker, so a hand-written comment or a quote of a
  record does not withdraw work. The row's Notes carry the same text without the marker. (The
  maintainer asked why a visible line alone would do; the marker avoids false positives, follows the
  `jira:` markers of ADR-0080 and loses nothing, since a manual close as `not_planned` is a signal
  of its own.)
- Q: Where does the alarm for a reopened withdrawn issue appear? → A: `factory_status.py` makes one
  `gh issue list --search` for open issues with the marker in a comment and returns them; the router
  shows the alarm beside the next work; on such an issue's branch the gate `withdrawn` blocks `pr`
  and `merge` anyway. A `dropped` row whose issue is open is already reported by
  `check_consistency.py` (`issue-open`).
- Q: When is work already merged into `develop`, in part or in full? → A: Any pull request merged
  into `develop` from a branch `<type>/N-…` or with `Closes #N` or `Refs #N` in its description: the
  script refuses and offers to close the work on what exists or a revert as new work. An epic is the
  exception: its `done` items stay `done`, its unfinished items and its `E` row become `dropped`.
- Q: Withdrawing an intake that triage already handed over (intake issue closed as completed, the
  new issues start with `From #N`)? → A: The script finds the derived issues and withdraws each by
  its own kind with the same precedence rules, and adds the record to the intake issue, which stays
  closed as completed (Done is monotonic, ADR-0081).
- Q: How does the router turn a Jira ticket key into an issue or a row before US-38? → A: Only
  through the marker `<!-- jira:start KEY -->` of an `af-intake` issue, without a Jira token; for any
  other key the router asks for the issue number or the row ID. US-38 adds the lookup of the
  ticket's Ref in Jira at the same place.
- Q: A new ADR? Breaking? → A: No new ADR: ADR-0082 and FR-51 cover the decision, the rest is
  feature-scoped. The title is `feat`: nothing a product relies on breaks (a new gate and a new
  refusal only stop withdrawn work).

### Session 2026-12-09 (review round 1, the maintainer)

- Q: Which issue does the roadmap pull request of a withdrawal use, when the withdrawn issue (and a
  withdrawn epic's issue) is closed with the record and the gate and the train stop its branches?
  → A: A new Task `Record the withdrawal of <subject>` that `withdraw.py --yes` opens on the same
  confirmation (parent: the current epic, unless it is the one withdrawn); `af-roadmap` sets the rows
  on its `docs/<task>-…` branch, `Closes #<task>`. The consistency check's `no-row` skips that title,
  as it skips deferred-findings issues. (Weighed: an exception in the rule for a `docs/` branch that
  only drops rows – the rule would read diffs and an intake pull request is `docs/` too; the current
  epic's issue – the issue-type gate stops it and it fails for an epic withdrawal.)

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Withdrawn work cannot reach a pull request or a merge (Priority: P1)

A parallel session is finishing a pull request for issue N while the maintainer withdraws N in
another session. When the parallel session runs `af-pr`, the router's state carries the gate
`withdrawn` and `af-pr` stops; when anyone runs `af-merge` for a pull request of N, the merge train
refuses before it touches the branch. The refusal names the signal (issue closed as `not_planned`,
row `dropped` on `develop`, the record, or the withdrawn intake issue) and who withdrew it.

**Why this priority**: ADR-0082's first decision driver: withdrawn work must not reach `main`. It is
the only part that guards against a race, and the other stories rely on it.

**Independent Test**: unit tests of the shared rule and of `factory_status.py` with a fake `gh`;
`merge-pr.sh --dry-run` against a fake `gh` that reports the issue closed as `not_planned`; the
`af-pr` eval of a withdrawal during a parallel pull request.

**Acceptance Scenarios**:

1. **Given** a work branch of issue N and N closed as `not_planned`, **When** `factory_status.py`
   runs online, **Then** `gates` holds `withdrawn` (blocks `pr`) and `withdrawn-merge` (blocks `merge`), and
   the reason names N and the signal.
2. **Given** the branch's own `docs/roadmap.md` shows N's row `in-progress` but `origin/develop`
   shows it `dropped`, **When** the state is read, **Then** the gate `withdrawn` is raised.
3. **Given** issue N is open again but carries a comment with the withdrawal marker, **When** the
   state is read, **Then** the gate `withdrawn` is raised and the reopened issue is listed as an
   alarm.
4. **Given** issue N's body starts with `From #M` and M carries the withdrawal record, **When** the
   state is read, **Then** the gate `withdrawn` is raised naming M.
5. **Given** a pull request of a withdrawn issue, **When** `scripts/merge-pr.sh <pr> --dry-run` runs,
   **Then** it exits 1 with a line naming the withdrawal, before any branch update.
6. **Given** no signal, **When** the state is read or the train runs, **Then** nothing changes
   (no gate, no refusal).

---

### User Story 2 - The maintainer withdraws a story, a task or a Bug in the chat (Priority: P1)

The maintainer says "withdraw US-xx" (or an issue number). The router recognises the intent, asks
for the reason and on whose behalf, runs the withdrawal preview and shows its consequences: the open
pull requests to close, the issue to close as `not_planned`, the row to set `dropped`. On a
confirmation the script closes the pull requests, then the issue, each with the record; for a story
or a task `af-roadmap` then sets the row `dropped` with the record in Notes in a small roadmap pull
request merged through `af-merge`. A Bug has no row and ends with its issue closed.

**Why this priority**: the core of FR-51; without it a withdrawal is a manual close that keeps no
order and no record.

**Independent Test**: unit tests of `withdraw.py` with a fake `gh`; the evals of a Bug with an open
pull request and a story with a pull request.

**Acceptance Scenarios**:

1. **Given** a Bug N with an open pull request that says `Closes #N`, **When** the maintainer
   withdraws N and confirms, **Then** the pull request is closed with the record, then N is closed
   as `not_planned` with the record, in that order.
2. **Given** a story US-xx with issue N and an open pull request from `feat/N-…`, **When** the
   maintainer withdraws it and confirms, **Then** the pull request and N are closed as above, and
   `af-roadmap` proposes the row `dropped` with Notes `Withdrawn by @<login> (on behalf of <Y>):
   <reason>` in a `docs/` pull request.
3. **Given** the maintainer has not confirmed, **When** the preview has run, **Then** nothing is
   closed, commented or written.
4. **Given** a pull request of N merged into `develop` (from `<type>/N-…`, or with `Closes #N` or
   `Refs #N`), **When** the maintainer asks to withdraw N, **Then** the script refuses and the agent
   offers to close the work on what exists or a revert as new work.
5. **Given** the `gh` user has only read or triage access, **When** a withdrawal is asked, **Then**
   the script refuses before any change.

---

### User Story 3 - The maintainer withdraws an intake (Priority: P2)

An intake issue (label `af-intake`) or a Jira ticket key whose intake issue carries
`<!-- jira:start KEY -->` is withdrawn: before intake (no pull request) the issue closes as
`not_planned` with the record; during intake (an open intake pull request) that pull request closes
first. After triage handed it over (intake issue closed as completed), the issues whose body starts
with `From #N` are withdrawn by their own kind, and the intake issue gets the record but stays closed
as completed.

**Why this priority**: two of ADR-0082's scenarios; it depends on Story 2's script.

**Independent Test**: unit tests of `withdraw.py` for the three intake states; the router's evals
(`af-factory`, whose fixture has the `gh` stub) for an intake withdrawn before and during intake.

**Acceptance Scenarios**:

1. **Given** an open intake issue without a pull request, **When** it is withdrawn and confirmed,
   **Then** it is closed as `not_planned` with the record.
2. **Given** an open intake issue with an open intake pull request, **When** it is withdrawn and
   confirmed, **Then** the pull request closes first, then the issue.
3. **Given** a Jira key `ABC-12` and an `af-intake` issue holding `<!-- jira:start ABC-12 -->`,
   **When** the maintainer asks to withdraw `ABC-12`, **Then** that issue is the subject.
4. **Given** a Jira key no intake issue holds, **When** it is asked, **Then** the router asks for the
   issue number or the row ID and changes nothing.
5. **Given** an intake issue closed as completed and two issues starting with `From #N`, one of them
   with work merged into `develop`, **When** the intake is withdrawn, **Then** the preview withdraws
   the open one and refuses the merged one, and the intake issue gets no record (it would withdraw
   the refused one); without a refusal it gets only the record.

---

### User Story 4 - The maintainer withdraws an epic that is partly done (Priority: P2)

The maintainer withdraws an epic `E<n>`. Its `done` items stay `done`; every unfinished item (any
state but `done` and `dropped`) is withdrawn as in Story 2 (pull requests, issue); the epic's issue
closes as `not_planned`; `af-roadmap` sets the `E` row and the unfinished rows `dropped` with the
record in one roadmap pull request. An unfinished item with work merged into `develop` is refused and
named, the rest proceeds.

**Why this priority**: an ADR-0082 scenario; less frequent than a single item.

**Independent Test**: unit tests of `withdraw.py` with a roadmap holding an epic and items in mixed
states; the `af-roadmap` eval of an epic partly done.

**Acceptance Scenarios**:

1. **Given** an epic with one `done`, one `in-progress` (open pull request) and one `planned` item,
   **When** it is withdrawn and confirmed, **Then** the `in-progress` item's pull request and issue
   close, the `planned` item's issue (if any) closes, the epic's issue closes, and the roadmap pull
   request sets the `E` row and the two unfinished rows `dropped`; the `done` row is unchanged.
2. **Given** the roadmap after that pull request, **When** `check_roadmap.py` runs, **Then** it
   passes.

---

### Edge Cases

- Several signals at once: the gate names the first found and counts the rest.
- `gh` unavailable or offline: `factory_status.py --offline` raises no `withdrawn` gate (unknown
  never blocks the state), and `merge-pr.sh` refuses, since it cannot merge without `gh` anyway;
  `withdraw.py` stops with the error and changes nothing.
- A row `dropped` on the branch but not yet on `origin/develop` (the roadmap pull request is not
  merged): the issue closed as `not_planned` is already a signal.
- An issue already closed as `not_planned` without a record (closed by hand): it is withdrawn work
  for the rule; a withdrawal through the script only adds the record.
- An issue closed as completed and asked to be withdrawn (not an intake): refused – it is done.
- A Jira draft the bot has not registered: outside the platform; the router says its author moves it
  back to New or leaves it (ADR-0082).
- A pull request closed by the withdrawal and reopened later: `af-merge` still refuses (the issue is
  withdrawn).
- A release pull request (`develop → main`) or a sync pull request: no issue of a work item, no
  withdrawal check.

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: A shared rule MUST decide whether an issue's work is withdrawn from these signals only:
  the issue closed as `not_planned`; its roadmap row `dropped` on `origin/develop`; a comment on it
  carrying `<!-- af-withdrawn -->`; and the same three for the issue named by its body's first line
  `From #N` (FR-51, FR-52).
- **FR-002**: `factory_status.py` MUST raise the gates `withdrawn` (blocks `pr`) and
  `withdrawn-merge` (blocks `merge`) for a work branch whose issue is withdrawn, with a reason naming the issue and the signal; offline it
  MUST raise none.
- **FR-003**: `factory_status.py` MUST list open issues that carry the withdrawal marker (one search)
  so that the router shows them as an alarm; the work stays withdrawn.
- **FR-004**: `af-pr` MUST stop on the gate `withdrawn` before it drafts anything; `merge-pr.sh` MUST
  refuse (exit 1) a pull request whose head branch's issue is withdrawn, before it updates the
  branch; `af-merge` MUST report that refusal.
- **FR-005**: `withdraw.py` MUST, without `--yes`, print the consequences of withdrawing an issue, a
  roadmap row (`E<n>`, `US-<nn>`, `T-<nn>`) or a Jira key found in an `af-intake` issue, and change
  nothing.
- **FR-006**: `withdraw.py` MUST refuse when the `gh` user lacks write access to the repository, or
  when a pull request of the work is merged into `develop` (from `<type>/N-…`, or with `Closes #N` or
  `Refs #N`), naming the pull request and the two offers (close on what exists, revert as new work);
  for an epic only the affected item is refused.
- **FR-007**: `withdraw.py --yes` MUST close every open pull request of the work first, each with the
  record, then close the issue as `not_planned` with the record; a failure MUST stop before the
  issue is closed.
- **FR-008**: The record MUST be a comment whose first line is
  `Withdrawn by @<login> (on behalf of <Y>): <reason>` and which holds `<!-- af-withdrawn -->`;
  "(on behalf of <Y>)" is left out when nobody else is named.
- **FR-009**: A withdrawn story, task or epic MUST end with its row(s) `dropped` and the record
  without the marker in Notes, written by `af-roadmap` in a roadmap pull request merged through
  `af-merge`, on the branch of the Task `Record the withdrawal of <subject>` that `withdraw.py --yes`
  opens; an epic's `done` items stay `done`.
- **FR-010**: Withdrawing an intake issue handed over by triage MUST withdraw the issues whose body
  starts with `From #N`, each by its kind, and record the withdrawal on the intake issue without
  reopening or closing it again – only when none of them was refused, since the record on the intake
  issue withdraws every issue that names it.
- **FR-011**: The router MUST recognise the intent "withdraw" for a Jira key, an issue or a roadmap
  row, ask for the reason (and on whose behalf), show the preview, and act only on a confirmation
  given in the session; `af-intake`, `af-triage` and `af-roadmap` MUST each describe their part.
- **FR-012**: Evals MUST cover the ADR-0082 scenarios: an intake withdrawn before and during intake,
  a Bug with an open pull request, a story with a pull request, an epic partly done, and a withdrawal
  while a parallel session prepares its pull request.
- **FR-013**: `docs/` MUST describe the withdrawal (the architecture's process and the router's state
  keys), the roadmap row of US-40 MUST be `done` and FR-51 `implemented` once its last item is done.

### Key Entities

- **Withdrawal record**: a comment on an issue and on each closed pull request: the line
  `Withdrawn by @<login> (on behalf of <Y>): <reason>` and the marker `<!-- af-withdrawn -->`.
- **Pull requests of the work**: for issue N, every pull request whose head is a branch
  `<type>/N-…` or whose description says `Closes #N` (or `Fixes`, `Resolves`) or `Refs #N`; the
  same set decides "merged into `develop`" (FR-006) and "to close" (FR-007).
- **Withdrawal signal**: one of the four facts of FR-001; the gate names the first found.
- **Subject**: what is withdrawn – an issue, a roadmap row (with its issue, if any) or a Jira key
  resolved to its intake issue.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: In the parallel-session scenario, 100% of attempts to open or merge a pull request for
  withdrawn work are refused before anything is pushed or merged.
- **SC-002**: In every withdrawal scenario, no issue is closed while a pull request of its work is
  still open, and every closed item carries the record naming who withdrew it and why.
- **SC-003**: No withdrawal is carried out on work that is merged into `develop`, in part or in full
  (except an epic's finished items, which stay done).
- **SC-004**: Work without any withdrawal signal sees no new gate and no new refusal (no regression of
  the existing `factory_status`, merge-train and skill tests and evals).

## Assumptions

- Core has no GitHub merge queue; "taking a pull request out of the merge queue" means closing it,
  which the merge train refuses (its first check is that the pull request is open).
- `gh issue list --search` over comments may lag behind; the alarm is advisory, and the gate on a
  branch reads the issue directly.
- Write access is the repository permission `write`, `maintain` or `admin` of the `gh` user; who the
  withdrawal is "on behalf of" is free text from the chat.
- The Jira Ref lookup (US-38) and the bot's projection (US-36) are out of scope; this item works
  without Jira.
- A product's sessions run the same managed scripts (`factory_status.py`, `merge-pr.sh`,
  `withdraw.py`), so the rule holds in products after the next sync.

## Sources *(mandatory)*

| Source | Reference | Used for |
|---|---|---|
| #418 | issue body, 2026-12-09 | scope and acceptance of US-40 |
| US-40 | `docs/roadmap.md`, epic E8 | the roadmap item this spec delivers |
| FR-51 | `docs/requirements/requirements.md` (accepted, CR-015) | the requirement this item implements |
| FR-52 | `docs/requirements/requirements.md` | `From #N` links an intake issue to the issue triage created |
| ADR-0082 | accepted 2026-12-09 | the withdrawal: intent, order, precedence, record, checks in `af-pr` and `af-merge` |
| ADR-0081 | accepted 2026-12-09 | Done is monotonic; `dropped` and `not_planned` project as Won't Do |
| ADR-0080 | accepted 2026-12-09 | the `jira:start KEY` marker of an intake issue |
| ADR-0079 | accepted 2026-12-09 | an intake issue keeps its type; intakes yield new issues |
| ADR-0033 | accepted | the router dispatches intents and holds the gates |
| ADR-0044 | accepted | core's roadmap; `af-roadmap` is its only writer |
| ADR-0002 | accepted | the merge train is the only merge path |
| FR-47 | implemented (CR-014) | consistency checks (`issue-open`, `row-behind`) |
