---
status: accepted
date: 2026-12-12
decision-date: 2026-12-12
deciders: Adam Dąbkowski
supersedes:
superseded-by:
refines: ADR-0062, ADR-0097, ADR-0109
---
# ADR-0117 The tracker and the dashboard decide an item's state by one shared rule

## Context and Problem Statement
The tracker bot (`scripts/tracker_sync.py`) computes each item's Jira state from GitHub and git: Done rules first,
then an open pull request (In Review), then a claim or a work branch (In Progress, ADR-0109), else the roadmap row's
state (ADR-0081, ADR-0094). The dashboard (ADR-0062) put each item in Plan's column by its roadmap row only. On
2026-12-11, Plan showed no work in progress while work was under way, and it disagreed with Jira. Bug #619, the work
that was under way, had no row and did not show at all (#622, US-55).

Two copies of the rule would drift, so the dashboard has to read the same rule as the bot. The published snapshot
(ADR-0084) changes only on pushes and pull request events, while a claim can happen at any time. Where does the rule
live, what does the dashboard contract carry, and how does the live layer follow it?

## Decision Drivers
- Jira and Plan show the same column for every roadmap item and Bug (FR-33, FR-65).
- The bot's behaviour does not change; its tests pass unchanged.
- The bot runs standard library only in products (it is managed into them).
- The local mode adds no GitHub request; the published dashboard pays for its live reads in anonymous requests
  (FR-54, ADR-0084).
- The dashboard contract stays schema 2, additive (ADR-0062).

## Considered Options
1. One standard-library module `scripts/item_state.py` used by the bot and the collector, with a TypeScript port for
   the live layer tested over shared cases.
2. The collector imports `tracker_sync.py` and calls its `compute`.
3. A second implementation of the rule in the collector.
4. A declarative rule table read by both.

## Decision Outcome
Chosen option: "1", because it moves the bot's rule out unchanged, keeps one Python source, and proves the browser's
copy against the same cases (the coordinator as PO proxy, 2026-12-11; #622).

| Element | Decision |
|---|---|
| The rule | `scripts/item_state.py`, standard library only, managed into products beside `tracker_sync.py` (`stacks/common/stack.yaml`). In order: the row's Done rules, a closed issue's resolution, an open pull request (a draft too) → in review, a claim (never an intake issue's assignee) or a work branch → in progress, else the default (the row's state; ready for a Bug); an Epic is done when all its items are |
| Its result | a neutral phase (`done` with a resolution, `ready-for-deployment`, `in-review`, `in-progress`, none). The bot maps it to Jira's states, the dashboard to board words: the row vocabulary plus `in-review` (Ready for Deployment and Done → `done`; Won't Do and Duplicate → `dropped`) |
| The bot | `tracker_sync.compute` uses the module and re-exports its mirrors; its output is unchanged |
| The contract (schema 2, additive) | `items[].state` is the computed state and `items[].row_state` the row's; each listed issue (spec 620's `issues[]`) has its own `state` and `signals` (claim, branch, open pull requests, stale claim, local session); `github.pull_requests[]` has `closes` |
| The collector's facts | the reads it already makes: the open issues and all issues with more fields, the open pull requests, the branches from git (`refs/heads`, `refs/remotes/origin`), the stale-claim warnings of the status document; worktree briefs in the local mode only. No history, so a merged pull request is plain Done |
| The live layer | one more anonymous request per read, `GET /repos/{r}/issues?state=open&per_page=100`. A TypeScript port (`dashboard/src/domain/state.ts`) recomputes the states from the live pull requests and claims and the snapshot's branches and Done facts. An issue the snapshot shows open but an uncut live list lacks is Done until the next snapshot (CR-031 on FR-54) |
| Agreement | `dashboard/src/test/item-state.cases.json`, read by the bot, the collector and the port |

### Consequences
- Good: Jira and Plan cannot drift; a change of the rule changes both, and the shared cases fail when they part.
- Good: every page that reads `items[].state` (Overview's stage progress and ready list, the Graph's statuses) shows
  the live state without a code change.
- Good: Bugs and Tasks without a row and their claims are visible on Plan.
- Bad: `items[].state` changes meaning for every reader of the contract; a reader that wants the row's word reads
  `row_state`.
- Bad: the rule exists twice, in Python and TypeScript; only the shared cases keep them equal.
- Bad: a published refresh costs one more anonymous request, and past 100 open issues the snapshot's claims stay.
- Bad: the board cannot tell Ready for Deployment from Done; both are Done on Plan.

### Confirmation
- `scripts/tests/test_item_state.py`: over the shared cases, the bot's Jira states, the collector's board words and
  their columns agree; the bot re-exports the module's mirrors.
- `dashboard/src/domain/state.test.ts`: the port gives the shared board words.
- The bot's own tests (`scripts/tests/test_tracker_sync*.py`) pass unchanged.
- `scripts/tests/test_factory_dashboard.py` (`LiveStates`): the collector makes the same `gh` calls as before.

## Pros and Cons of the Options

### 1. One module, a port and shared cases (chosen)
- Good: one Python source; the bot's behaviour pinned by its tests; the port checked against the same cases.
- Good: the module is small enough to read and to port.
- Bad: a second copy in TypeScript that a change must follow.

### 2. The collector imports the bot
- Good: no new module.
- Bad: the dashboard loads the whole Jira client, and the rule stays hidden in a 3,300-line module.
- Bad: the browser still needs its own copy.

### 3. A second implementation in the collector
- Good: no change to the bot.
- Bad: two Python copies of one rule: the defect itself.

### 4. A declarative rule table
- Good: one data source for Python and TypeScript.
- Bad: the rule has an order, roll-ups and a Done-with-code step that a table would only obscure.

## More Information
- Refines ADR-0062 (Plan's columns and the contract's `items[].state`), ADR-0097 (the contract's facts) and ADR-0109
  (the claim rule, now shared).
- Related: FR-33, FR-54 (CR-031), FR-65, ADR-0081, ADR-0084, ADR-0094, ADR-0113 (Plan's colour budget); spec
  `specs/622-live-plan-state/`; roadmap US-55; #622.
