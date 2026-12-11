# Feature Specification: A tracker-sync push run only relays, so the merge train never stops on a cancelled one (#619)

**Feature Branch**: `fix/619-tracker-sync-push-relay`

**Created**: 2026-12-11

**Status**: Draft

**Input**: Bug #619 (P1, epic E8): since #605 (US-54) the managed workflow `tracker-sync` runs its Jira job on
`push`, `issues` and `workflow_dispatch` events in one concurrency group `tracker-sync`
(`cancel-in-progress: false`). GitHub keeps one pending run per group and cancels the older pending one. After a
merge that closes an issue, the squash push, the `issues: closed` event and the relay's dispatch queue runs at the
same moment, and sometimes the `push` run is the cancelled one (2026-12-11, after #618: run 48774730773 on
`7d20292`). The merge train (`scripts/merge-pr.sh`, spec 227) counts only `push`, `pull_request` and
`pull_request_target` runs, reports `develop` "not green" and stops until someone reruns the cancelled run. The
workflow is a managed product file, so every product inherits the stop. The fix: a `push` run no longer does Jira
work; it only relays a dispatch, so no run the train counts ever enters the group.

## Clarifications

### Session 2026-12-11 (af-grilling; the maintainer answered himself)

- Q: Where is the fix – the workflow, the merge train's rule, or both? → A: The workflow only. A `push` run no
  longer runs job `jira`: like the pull-request relay, a relay job dispatches `tracker-sync` in mode `project` on
  the pushed branch (`develop` or `main`). No run the merge train counts (`push`, `pull_request`) enters the
  concurrency group `tracker-sync` or calls Jira; job `jira` runs on `issues`, `schedule` and `workflow_dispatch`,
  still in the one group, so Jira writes stay serialised. `scripts/merge-pr.sh` stays strict: a cancelled check is
  not green.
- Q: Is the workflow fix enough? → A: Yes for #619. The same class of race exists in theory in the managed
  `dashboard.yml` (group `dashboard-pages`, a push and a dispatch on `develop`); it is out of scope, recorded as an
  observation.
- Q: The router reads the alarms from the latest finished `tracker-sync` run of any event, and a `push` run will
  carry no report, like a `pull_request` relay run and a cancelled run today. Is that in scope? → A: Yes:
  `scripts/tracker_read.py` reads the latest finished run that ran job `jira` – it skips `push` and
  `pull_request` runs and cancelled runs – with a test, so "alarms unknown" never appears only because a relay run
  finished last.
- Q: What does a relay do when its dispatch fails? → A: Three attempts, 10 seconds apart; after the third failure
  the run fails. The same rule for both relays (after a push and after a pull-request event).
- Q: How is the decision recorded? → A: A short ADR, status `proposed`, that refines ADR-0078 and ADR-0109 (no run
  the merge train counts enters the group `tracker-sync` or calls Jira; a `push` or `pull_request` event only
  dispatches). The maintainer accepts it later in a lean pull request. `docs/tech.md` ("Bot `tracker-sync`") and
  `docs/runbooks/jira-overlay.md` describe the mechanism.

### Session 2026-12-11 (speckit-clarify; the maintainer)

- Q: Does the relay after a push dispatch every time, also when the merge's `pull_request: closed` relay already
  dispatched? → A: Every time: a merged pull request from a fork or Dependabot has no pull-request relay, so only
  the push guarantees the projection; the extra run collapses into the group's one pending run.

## User Scenarios & Testing *(mandatory)*

### User Story 1 - The merge train goes on after a merge that closes an issue (Priority: P1)

The coordinator runs the merge train on `develop`. A merge closes an issue, and `tracker-sync` gets a push, an
issue event and a dispatch at the same moment. Whatever GitHub cancels in the group, the push run's checks on the
new `develop` commit pass, and the next `merge-pr.sh` run finds `develop` green without a manual rerun.

**Why this priority**: today the train stops at random after any merge that closes an issue, in core now and in
every product after its next sync (the bug).

**Independent Test**: read the managed workflow: on a `push` event no job joins the concurrency group and no job
holds the Jira token; the relay's dispatch step, run in a shell with a stub `gh`, dispatches mode `project` on the
pushed branch.

**Acceptance Scenarios**:

1. **Given** the overlay is on and a merge pushes to `develop`, **When** the push run starts, **Then** it runs only
   the relay, which dispatches `tracker-sync` in mode `project` on `develop` and passes; job `jira` is skipped in
   that run.
2. **Given** a push to `main` (a release or a hotfix), **When** the push run starts, **Then** the relay dispatches
   mode `project` on `main`.
3. **Given** the push, the issue event and the dispatch queue runs together, **When** GitHub cancels a pending run
   of the group, **Then** the cancelled run is an `issues` or `workflow_dispatch` run, which the merge train does
   not count, and the push run on the commit is green.
4. **Given** the overlay is off (`external-tracker` absent or `none` on the pushed branch), **When** the push run
   starts, **Then** the relay dispatches nothing and passes.

---

### User Story 2 - Jira still follows every push, one writer at a time (Priority: P1)

A maintainer relies on Jira mirroring `develop` and `main`. After the change a push still leads to a projection in
mode `project`, now through a dispatch, and every Jira write still runs in the one concurrency group.

**Why this priority**: the fix must not lose the projection after a push (FR-49) nor the serialised writes
(ADR-0078, ADR-0109).

**Independent Test**: the workflow's job `jira` runs only on `issues`, `schedule` and `workflow_dispatch` events,
with the group `tracker-sync` and `cancel-in-progress: false`, and the relay's dispatch names mode `project`.

**Acceptance Scenarios**:

1. **Given** a push to `develop`, **When** the dispatched run starts, **Then** its job `jira` runs mode `project`
   with the token, in the group `tracker-sync`.
2. **Given** a dispatch fails once and then succeeds, **When** the relay retries, **Then** the projection is
   dispatched and the push run passes.
3. **Given** the dispatch fails three times, **When** the relay gives up, **Then** the push run fails with the
   error, visibly, and the hourly `full` run catches Jira up.

---

### User Story 3 - The router reads the alarms of the latest run that ran the bot (Priority: P2)

The router (`af-factory`) shows `tracker-sync`'s alarms from the latest finished run's report. After the change
the latest finished run is often a relay run (after a push or a pull-request event) or a cancelled run, which has
no report. The router reads the latest finished run that ran job `jira` instead, so it never says "alarms unknown"
only because a relay finished last.

**Why this priority**: without it the fix would make the router's Jira state "unknown" after every merge for
minutes; the alarms themselves are unchanged.

**Independent Test**: with a fake `gh`, the newest finished runs are a `push` run, a `pull_request` run and a
cancelled `issues` run, followed by a `schedule` run with a report; `tracker_read.py report` reads the `schedule`
run's report.

**Acceptance Scenarios**:

1. **Given** the newest finished runs are relay runs and a cancelled run, **When** the router reads the report,
   **Then** it reads the newest finished `issues`, `schedule` or `workflow_dispatch` run that was not cancelled.
2. **Given** no such run among the runs it lists, **When** the router reads the report, **Then** the alarms are
   unknown with a reason that says no finished run ran the bot – never "none".

### Edge Cases

- A push by a token that may not dispatch (a Dependabot push runs on its own `dependabot/…` branches, never on
  `develop` or `main`): the push trigger lists only `develop` and `main`, so no relay runs for it.
- The first push of a new product starts no workflow at all (spec 327); nothing changes there.
- A dispatched run that is itself cancelled as a pending run: another pending run of the group takes its place and
  projects the state as it is then; the merge train does not count dispatch runs on a commit that has push runs.
- A run whose job `jira` failed with an alarm is a finished, not cancelled run: the router reads its report.
- A relay run on a pull request from a fork or Dependabot is still skipped (ADR-0109).
- A merge into `develop` dispatches twice (the push relay and the `pull_request: closed` relay) and the `issues`
  event runs the bot too: the group keeps one pending run, which projects the newest state; nothing is lost.
- A merged pull request from a fork or Dependabot gets no pull-request relay; the push relay still dispatches.
- The same race in the managed `dashboard.yml` (`dashboard-pages`) is not fixed here (out of scope).

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: On a `push` event the managed workflow `tracker-sync` MUST NOT run job `jira` nor any job in the
  concurrency group `tracker-sync`, and MUST NOT give any job of that run the Jira token or the Environment `jira`.
- **FR-002**: On every `push` event to `develop` or `main` a relay job MUST read the pushed branch's profile and,
  with `external-tracker: jira`, dispatch `tracker-sync` in mode `project` (not a dry-run) on that branch – also
  when the merge's pull-request relay dispatched too; with the overlay off it MUST dispatch nothing and pass.
- **FR-003**: Job `jira` MUST run only on `issues`, `schedule` and `workflow_dispatch` events, in the one
  concurrency group `tracker-sync` with `cancel-in-progress: false`; the mode per event stays: `issues` → `project`,
  `schedule` → `full`, `workflow_dispatch` → its input.
- **FR-004**: The relay after a `pull_request` event MUST stay as it is apart from the retries of FR-005 (ADR-0109: checks out `develop`, reads its
  profile, dispatches mode `project` on `develop`, skips fork and Dependabot pull requests, holds no secret).
- **FR-005**: Each relay MUST try its dispatch up to three times, 10 seconds apart, and fail the run after the third
  failed attempt with the dispatch's error; a later success passes.
- **FR-006**: A relay job MUST hold no secret, no Environment and no permission beyond `contents: read` and
  `actions: write`, and MUST pass values to its shell only through `env`.
- **FR-007**: `scripts/tracker_read.py` MUST read the report of the newest finished `tracker-sync` run whose event
  is `issues`, `schedule` or `workflow_dispatch` and whose conclusion is not `cancelled`; when none of the listed
  runs qualifies, the alarms and warnings MUST be unknown with a reason that names it. This is how FR-57's "latest
  finished `tracker-sync` run" is read (see Assumptions).
- **FR-008**: The merge train's rule (`scripts/merge-pr.sh`, `CHECK_RUNS_JQ`, spec 227) and the guard "CI and the
  merge train never call Jira" MUST stay unchanged.
- **FR-009**: Core's copy `.github/workflows/tracker-sync.yml` MUST stay equal to the managed source (`factory sync
  --check`); products get the change with their next product sync, without any action of theirs (not breaking).
- **FR-010**: A proposed ADR MUST record the rule (no run the merge train counts enters the group `tracker-sync` or
  calls Jira; a `push` or `pull_request` event only dispatches) as a refinement of ADR-0078 and ADR-0109, and
  `docs/tech.md` ("Bot `tracker-sync`") and `docs/runbooks/jira-overlay.md` MUST describe the relay after a push.

### Key Entities

- **Push run**: the workflow run of a `push` event on `develop` or `main`; the merge train counts its checks.
- **Relay**: a job without secrets that dispatches the workflow in mode `project`; after a push and after a
  pull-request event.
- **Bot run**: a run of an `issues`, `schedule` or `workflow_dispatch` event whose job `jira` holds the token,
  writes to Jira one at a time and leaves the report `tracker-sync-report`.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: After any merge, the push run of `tracker-sync` on the new `develop` commit is never cancelled by the
  concurrency group; the merge train needs no manual rerun of it (0 stops of the kind of 2026-12-11).
- **SC-002**: Every push to `develop` or `main` with the overlay on leads to at least one dispatched projection in mode
  `project`, and Jira writes still never run in parallel.
- **SC-003**: A Jira outage or an alarm never makes `develop`'s push run red.
- **SC-004**: The router reports `tracker-sync`'s alarms from a run that ran the bot in every case where such a run
  is among the listed runs; "alarms unknown" appears only when none is.

## Assumptions

- GitHub lets `GITHUB_TOKEN` start a `workflow_dispatch` run (the exception the pull-request relay already relies
  on, ADR-0109), and `actions: write` suffices.
- A dispatched run checks out the branch tip at dispatch time; projecting the newest state is what mode `project`
  wants (ADR-0078: the latest pending run projects the state as it is then).
- A push to `develop` or `main` comes from a merged pull request or a release step run by a person, never by
  Dependabot's read-only token.
- FR-57 (implemented) shows "the alarms, then the warnings, of the latest finished `tracker-sync` run". `tracker-sync`
  is the bot (`docs/tech.md`, "Bot `tracker-sync`"), and a relay run or a cancelled pending run never runs it, so the
  latest finished run of the bot is what FR-57 names; its wording holds and needs no change request. Before #605
  every run of the workflow ran the bot, so the two readings were the same.
- The latest 20 finished runs hold at least one bot run in normal operation (the hourly `full` in working hours and
  every issue event run the bot).

## Sources *(mandatory)*

**Jira**: –

| Source | Reference | Used for |
|---|---|---|
| #619 | issue body, 2026-12-11 | the defect, the run ids, the expected result |
| FR-49 | register row (accepted) | one workflow with one concurrency group; projection after a push; no Jira from CI or the train |
| FR-65 | register row (implemented) | the event triggers and the relay; one run at a time |
| FR-57 | register row (implemented) | the session shows the alarms of the latest finished run of the bot |
| ADR-0078 | Decision Outcome | the one writer, the concurrency group, the modes per event |
| ADR-0109 | "Triggers" | the relay pattern this fix reuses for the push |
| specs/227-newest-check-run | spec 227 | the merge train's check-run rule, unchanged |
| specs/593-jira-claim-in-progress | research D4 | concurrency moved to job `jira` |
| https://docs.github.com/en/actions/using-jobs/using-concurrency | concurrency groups | one pending run per group; the older pending run is cancelled |
