---
status: proposed
date: 2026-12-11
decision-date:
deciders: Adam Dąbkowski
supersedes:
superseded-by:
refines: ADR-0080, ADR-0081
---
# ADR-0109 A Jira ticket is In Progress while its issue is claimed, and tracker-sync also runs on issue and pull-request events

## Context and Problem Statement
`tracker-sync` computes In Progress only from a work branch `<type>/<N>-…` on `origin` without an
open pull request (`scripts/tracker_sync.py`, `compute`; spec 429 Clarifications). Sessions work in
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
  alike. Choosing an item to work on is the approval for that claim; the claim is a GitHub write the
  item's start already implies (ADR-0100).
- **End of a claim.** Closing the issue ends it. A pause (`af-handoff`) keeps it. A withdrawal
  (ADR-0082) and an explicit abandonment of the item remove the assignee.
- **Stale claims.** `check_consistency.py` reports the drift `stale-claim`: an open issue assigned
  for 5 working days with no work branch on `origin` and no pull request. It is a warning: it does
  not block the stage or the release.
- **A ticket from the start.** A `US-` or `T-` row reaches `develop` before its work starts
  (`af-roadmap`, a lean pull request): the router's gate, which refuses a work branch whose issue no
  roadmap item names, reads the roadmap of `develop`, not of the branch. The Ref of ADR-0079 is
  unchanged.
- **Triggers.** The managed workflow also runs mode `project` on `issues` (opened, assigned,
  unassigned, closed, reopened) and `pull_request` (opened, reopened, ready_for_review, closed). The
  hourly `full` stays as the safety net; `concurrency: tracker-sync` keeps one writer at a time. A
  pull request from a fork does not run the job (no secrets). There is still no
  `pull_request_target`, and issue text reaches the bot only through the API.
- **Products** get it with the same sync: the workflow and the script are managed files. A product
  without the overlay makes no Jira call, as before. Not breaking.

### Consequences
- Good: Jira shows work in local sessions within a minute of its start; In Review follows an opened
  pull request at once instead of at the next merge.
- Good: every planned item has its ticket before its work starts.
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
- In core: after the merge, a claimed item shows In Progress in `AF` on the next run.

## Pros and Cons of the Options

### 1. The claim and event triggers
- Good: no push of code; GitHub stays the source; the assignee already means a claim (ADR-0080).
- Good: works for a person working without an agent.
- Bad: a stale claim needs a drift check.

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
- Refines ADR-0080 (the assignee as a claim, now also for work issues) and ADR-0081 (the state table:
  In Progress).
- Related: FR-49, FR-57, FR-65, CR-027, ADR-0078, ADR-0079, ADR-0082, ADR-0094, ADR-0100;
  roadmap US-54 under E8.
- Source: the Jira status verification of 2026-12-11 and the maintainer's feature grilling the same
  day (eleven decisions).
