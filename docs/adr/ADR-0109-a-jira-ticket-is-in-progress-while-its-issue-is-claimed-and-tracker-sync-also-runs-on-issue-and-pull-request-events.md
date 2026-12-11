---
status: accepted
date: 2026-12-11
decision-date: 2026-12-11
deciders: Adam Dąbkowski
supersedes:
superseded-by:
refines: ADR-0078, ADR-0080, ADR-0081, ADR-0100
---
# ADR-0109 A Jira ticket is In Progress while its issue is claimed, and tracker-sync also runs on issue and pull-request events

## Context and Problem Statement
For an open issue, `tracker-sync` computes In Progress from a work branch `<type>/<N>-…` on `origin`
without an open pull request, or from its roadmap row (`in-progress`, or `done` while the issue is
open; `scripts/tracker_sync.py`, `compute`; spec 429 Clarifications). Rows change only by a merge,
so for work under way the branch is the signal that counts. Sessions work in
local worktrees and push the branch together with the pull request, so a ticket goes from To Do
straight to In Review. The workflow runs `project` on a push to `develop` or `main` and `full` on an
hourly cron (ADR-0078); the cron ran once in the first 20 hours of core's overlay, so a pull request
opened between merges moved its ticket only with the next merge. The verification of 2026-12-11
found seven active sessions and no Story, Task or Bug in In Progress, three tickets waiting for In
Review, and six items with no ticket at all, because their roadmap rows stood only on their pull
request branches (`check_consistency.py`, drift `no-row`). How does Jira show the work that is
under way, while GitHub stays the only source and the bot the only writer?

## Decision Drivers
- Jira shows the state of the work as it is, including work in local sessions (FR-49).
- GitHub stays the source of truth and `tracker-sync` the one writer to Jira (ADR-0078); agents
  read Jira only (FR-57).
- No push without the maintainer's approval (AGENTS.md); no extra CI or review runs on empty changes.
- The token reaches only reviewed code: the Environment `jira` admits `develop` and `main` only
  (ADR-0078, `docs/runbooks/jira-overlay.md`).
- One rule for core and products, for agents and people.

## Considered Options
1. The claim: an open issue with an assignee is In Progress; the bot also runs on issue and
   pull-request events.
2. An early push: the work branch is pushed when it is created; the rule stays as it is.
3. A draft pull request when the work starts, counted as In Progress.
4. The session reports its state to Jira itself.

## Decision Outcome
Chosen option: "1", because it shows local work without pushing code, keeps GitHub as the source and
the bot as the one writer, and reuses the assignee that already means a claim (ADR-0080).

- **State.** The computed state of an open issue of a roadmap row or of a Bug issue, in order: an
  open pull request (a draft included) → In Review; a work branch `<type>/<N>-…` on `origin` or at
  least one assignee → In Progress; otherwise the state of its row (or To Do for a Bug). Any
  assignee counts. The claim wins over a row that is `planned` or `ready`. The Done rules of
  ADR-0081 and ADR-0094 are unchanged and come first. An intake issue keeps its own states
  (ADR-0080): its assignee is the intake claim, not In Progress.
- **Who claims.** The script that creates a work branch – the `before_specify` hook
  (`speckit-ai-factory-feature`) and the lean `docs/` branch script – assigns the issue to the
  person running it (`gh issue edit <N> --add-assignee @me`), in the lead's session and in a worker
  alike. Choosing an item to work on is the approval for that claim. For a worker this widens what
  the start of an item approves (ADR-0100: pushing its branch and opening its pull request) by the
  claim of its own issue, nothing else; `AGENTS.md` and the gated skills say so with the
  implementation.
- **End of a claim.** Closing the issue ends it. A pause (`af-handoff`) keeps it. A withdrawal
  (ADR-0082) and an explicit abandonment of the item remove the assignee.
- **Stale claims.** `check_consistency.py` reports the drift `stale-claim`: an open issue assigned
  for 5 working days with no work branch on `origin` and no pull request. It is a warning: it does
  not block the stage or the release.
- **A ticket from the start.** `af-roadmap` lands a new `US-` or `T-` row on `develop` in a lean
  pull request before its work starts. The router's gate, which refuses a `feat/` branch whose issue
  no roadmap item names, reads the roadmap of `develop`, not of the branch; a Task on another branch
  type is not gated, and the drift `no-row` of `check_consistency.py` still lists an open Task
  without a row. The Ref of ADR-0079 is unchanged.
- **Triggers.** The managed workflow also runs mode `project` on `issues` (opened, assigned,
  unassigned, closed, reopened): GitHub runs these on the default branch, so the job takes the token
  as a push to `develop` does. A `pull_request` event (opened, reopened, ready_for_review, closed)
  never gets the token: a relay job without secrets, with only `actions: write`, dispatches the
  workflow in mode `project` on `develop` (`workflow_dispatch`, which `GITHUB_TOKEN` may start), so
  the token still runs only the reviewed code of `develop` and the Environment `jira` keeps its
  branch rule. The relay skips a pull request from a fork, whose token could not dispatch anyway.
  There is still no `pull_request_target`, and issue text reaches the bot only through the API. The
  hourly `full` stays as the safety net; `concurrency: tracker-sync` keeps one writer at a time.
- **Products** get it with the same sync: the workflow and the script are managed files. A product
  without the overlay makes no Jira call, as before. Not breaking.

### Consequences
- Good: Jira shows work in local sessions within a minute of its start; In Review follows an opened
  pull request at once instead of at the next merge.
- Good: every User Story has its ticket before its work starts; a Task has one as soon as
  `af-roadmap` lands its row, and `no-row` shows one that has none.
- Bad: a pull-request event costs two runs (the relay and the projection).
- Bad: an assignee says "someone took it", not "a session is alive"; a forgotten claim keeps a
  ticket in In Progress until the drift `stale-claim` shows it or someone removes the assignee.
- Bad: more workflow runs (one per issue or pull-request event), each a full read of issues and
  pull requests; mode `project` and the concurrency group keep the writes the same.
- Bad: a roadmap row needs a small lean pull request before the work, where today it often travels
  with the work.

### Confirmation
- The bot's tests on the fake Jira: an assigned open issue without a branch or pull request is In
  Progress; an unassigned one returns to its row's state; a pull request wins over the claim; an
  intake issue's assignee does not change its ticket's state.
- A test of the managed workflow's triggers and of the fork guard.
- `check_consistency.py` tests for `stale-claim`; the router's gate test with a row only on the branch.
- A test of the relay: a `pull_request` event dispatches mode `project` on `develop`, its job has no
  secret and no Environment, and a fork pull request dispatches nothing.
- In core: after the merge, a claimed item shows In Progress in `AF` on the next run.

## Pros and Cons of the Options

### 1. The claim and event triggers
- Good: no push of code; GitHub stays the source; the assignee already means a claim (ADR-0080).
- Good: works for a person working without an agent.
- Bad: a stale claim needs a drift check.
- Bad: a pull-request event needs the relay; `pull_request_target`, the shorter way, was rejected: it
  gives the token to runs of fork pull requests too and stays safe only while nobody checks out the
  pull request's head.

### 2. An early push of the work branch
- Good: no change to the bot's rule.
- Bad: every push needs the maintainer's approval; empty branches and CI noise.
- Bad: does not help an item without a row on `develop`; a push still does not trigger the bot.

### 3. A draft pull request at the start
- Good: the work is visible on GitHub too.
- Bad: a draft counts as In Review today (the T-50 trial); CI and the review run on an empty change.

### 4. The session reports its state to Jira
- Good: shows exactly the live sessions.
- Bad: breaks the one writer (ADR-0078) and the read-only agents (FR-57); every session would need a
  write token; Jira would hold a state GitHub does not.

## More Information
- Refines ADR-0078 (when the bot runs: also on issue events and, through the relay, on pull-request
  events), ADR-0080 (the assignee as a claim, now also for work issues), ADR-0081 (the state table:
  In Progress) and ADR-0100 (a worker's start of an item also covers the claim of its issue).
- Related: FR-49, FR-57, FR-65, CR-027, ADR-0078, ADR-0079, ADR-0082, ADR-0094, ADR-0100;
  roadmap US-54 under E8.
- Source: the Jira status verification of 2026-12-11 and the maintainer's feature grilling the same
  day (eleven decisions).
