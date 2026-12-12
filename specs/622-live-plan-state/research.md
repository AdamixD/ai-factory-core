# Research: Plan shows the live state of each item (#622)

## R1. The shape of the shared rule

- **Decision**: `scripts/item_state.py` (standard library only) holds the rule as pure functions over plain
  facts:
  - the issues as REST-like dicts: `number`, `state`, `state_reason`, `assignees`, `labels`, `type`;
  - the pull requests: `number`, `state`, `head.ref`, `body`, `merged_at`, `merge_commit_sha`, `base.ref`;
  - the branch names, whether a release tag exists, and two callables, `on_main(sha)` and `first_tag(sha)`.

  It returns a `Phase`: `name` is `done`, `ready-for-deployment`, `in-review`, `in-progress` or `None` (the
  default applies), plus `resolution`, `reason` and `version`.

  Functions:
  - `facts(...)` indexes the inputs, as `compute` does today;
  - `of_issue(facts, n)`;
  - `of_row(facts, row)`: the row's Done rules first, then `of_issue`;
  - `epic_rollup(epic, items, row_state)`.

  `tracker_sync.compute` keeps its signature and output. It builds `Desired` from the phases and maps
  `None` to `ROW_STATES[row.state]` (or To Do for a Bug), as before.
- **Rationale**: The bot is the reference implementation, and its tests pin every branch of the rule (spec 429,
  US-54, spec 624). A pure function over facts can be fed by the bot's `GitHub` and `Git` classes and by the
  collector's `gh` reads, and ported to TypeScript line by line.
- **Alternatives considered**:
  - The dashboard imports `tracker_sync` itself. Rejected: it would load the whole Jira client, and the bot's
    rule would stay hidden in a 3,300-line module.
  - A JSON rule table. Rejected: the rule has ordering and roll-ups that a table would only obscure.

## R2. Keeping the bot's behaviour and its mirrors

- **Decision**: `tracker_sync.py` imports `item_state` (its directory is on `sys.path[0]` when it runs as
  `python3 scripts/tracker_sync.py`). It re-exports `ITEM_ID`, `CLOSING`, `BRANCH_TYPES`, `WORK_BRANCH` and
  `claimed`, so the mirror test (`test_tracker_sync_projection.Mirrors`) and every caller keep working.
  `item_state.py` is added to `managed:` in `stacks/common/stack.yaml`, beside `tracker_sync.py`. The comment "the
  bot is self-contained" becomes "the bot and the rule module are standard library only".
- **Rationale**: FR-002 and SC-004: the bot's tests pass unchanged. The tracker-sync workflow runs the script from
  `scripts/`, so the sibling import resolves in core and in products.
- **Alternatives considered**: Vendoring a copy of the rule into each script. Rejected: two copies are the defect
  being fixed.

## R3. Board words

- **Decision**: `item_state.board(phase, default)` maps a phase to a board word:
  - `done` with resolution Won't Do or Duplicate → `dropped`;
  - any other `done`, and `ready-for-deployment` → `done`;
  - `in-review` → `in-review`;
  - `in-progress` → `in-progress`;
  - `None` → the default: the row's state for a row, `ready` for an issue of its own.

  The app's `boardColumn` gains `in-review`. Since Jira's default for a `deferred` or `needs-clarification` row is
  Approved Backlog, the agreement test compares columns: Approved Backlog → planned, To Do → ready, In Progress →
  in-progress, In Review → in-review, Ready for Deployment and Done → done.
- **Rationale**: The row vocabulary stays what every other page reads, and `in-review` is the one new word.

## R4. What the collector reads (no new `gh` call)

- **Decision**:
  - The open-issue read (`read_github`, 60 s) adds `assignees,labels` to its `--json` fields.
  - The all-issues read (`read_all_issues`, 600 s, from spec 620) adds `state,stateReason,assignees,labels` in
    its first attempt. The fallbacks for an older `gh` keep their fields.
  - Issue facts merge both reads, and the open read wins. When the open list is complete (not cut), an issue
    missing from it is closed, with its reason from the all-issues read, or completed.
  - The open pull requests (`gh pr list`, which already reads `body`) give `head.ref`, `body` and `state: open`.
  - Merged pull requests are not passed. Ready for Deployment and Done land in the same column, and the board needs
    no version.
  - Branches come from `git for-each-ref refs/heads refs/remotes/origin`, the bot's own read. The CI snapshot
    checks out with `fetch-depth: 0`, so origin's branches are there.
  - `released` is false: no ancestry calls.
- **Rationale**: FR-012 rules out new GitHub requests. The board columns do not depend on Done with code.
- **Alternatives considered**:
  - Reading branches with `gh api …/branches`. Rejected: one more call, and the bot reads git.
  - Passing merged pull requests from the GraphQL nodes. Rejected: they give no body, and the column would not
    change.

## R5. Stale claim and session

- **Decision**: The stale claim comes from `status.github.consistency.warnings`, the entries with
  `kind == "stale-claim"`, `subject == "#N"`. That is the status document the collector already embeds.

  For the session, in the local mode only:
  - `git worktree list --porcelain` gives each worktree;
  - `git -C <path> rev-parse --absolute-git-dir` gives its git directory;
  - `af-brief.md` there with no `af-report.md` beside it means a session is running;
  - the issue comes from the brief's first heading, `^# Brief: .*?#([1-9]\d*)\b`.

  A snapshot (`--mode snapshot`) never reads worktrees.
- **Rationale**: Both facts already exist. The stale-claim warning needs issue events per candidate, which the
  consistency check pays only when some claim is a candidate.

## R6. The live port and the open-issue read

- **Decision**:
  - `dashboard/src/domain/state.ts` ports `facts`, `ofIssue`, `ofRow` and `epicRollup` without git: `released` is
    false.
  - `GitHubPublicSource.read` adds one request, `GET /repos/{r}/issues?state=open&per_page=100`, and drops the
    entries that are pull requests. A full page counts as cut.
  - `Overlay` gains `issues: { open: LiveIssue[]; cut: boolean } | null`, and `budget().needed` gains 1.
  - `applyOverlay` rebuilds the facts:
    - the issue facts come from the snapshot's `issues[]` (a snapshot state `done`/`dropped` means closed, with
      its resolution), overridden by the live list for the issues it holds;
    - an issue the snapshot shows open but an uncut live list does not hold is closed;
    - the pull requests come from the live list, linked by branch or by `closes`;
    - the branches come from the snapshot's `signals.branch`.

    It then recomputes `items[].state`, `issues[].state` and `issues[].signals`.
  - `PARTS` gains `issues`, and Plan labels its panel `["document", "pull-requests", "issues"]`.
- **Rationale**: FR-009 requires the same rule, one request and live claims.
- **Closing keywords**: The snapshot's `github.pull_requests[]` gains `closes`: the issues its body names with
  `Closes/Fixes/Resolves #N`. The live source computes the same from the REST `body`, so a pull request linked
  only by its body counts in both places.

## R7. Shared fixtures

- **Decision**: `dashboard/src/test/item-state.cases.json` holds a list of cases. Each case has `rows`, `issues`,
  `pulls`, `branches`, `tags`, `on_main` and `expected: {ref: {jira, board}}`.
  - `scripts/tests/test_item_state.py` runs `tracker_sync.compute` (with a fake `Git` built from the case) and
    the dashboard's computation over each case, and checks `expected.jira`, `expected.board`, and the column
    agreement.
  - `dashboard/src/domain/state.test.ts` imports the same JSON and checks `expected.board`.
- **Rationale**: vitest includes `src/**`, and a JSON import outside the dashboard's root is fragile under Vite's
  file-system rules. Python tests in core already read `dashboard/` (`test_dashboard_bundle.py`).

## R8. The board's look (ADR-0113 colour budget, maintainer's notes on #622)

- **Decision**:
  - Columns: Planned, Ready, In progress, In review, Done. Each header shows a state dot in its tone (neutral,
    info, info, info, success) and the count in a pill (`Badge variant="secondary"`, tabular numbers).
  - The card's status line opens with a dot: info, or destructive when its checks fail, or warning for a stale
    claim. The dot carries `motion-safe:animate-pulse` while checks are pending or a session runs (opacity only,
    nothing moves under reduced motion, ADR-0036).
  - A stale-claim card carries `border-warning` and `bg-warning/10`. No other card is tinted.
  - A rowless card shows `#<n>` and a type badge.
  - The texts live in `en.ts` and `pl.ts`.
- **Rationale**: These are the maintainer's decisions of 2026-12-11. T-99's tokens already give `--info` and
  `--warning`.
- **Implementation note** (review round 1): the dashboard's UX lint forbids `animate-*` classes in product code
  ("AI slop: bouncing, pulsing, blinking"; use Spinner or Skeleton) and rule E10 gives a status colour only to
  `StatusBadge`. So the header's dot is a `StatusBadge` with the column's name; the card's line is a `StatusBadge`
  with the reason, the details after it (a branch in monospace), and a tinted warning `StatusBadge` "claim stale"
  in place of the card tint; a rowless card's type is the catalogue's `TypeIcon`. The pulse is the catalogue's
  `Spinner`, rendered only when the user does not ask for reduced motion. Changing either rule is a catalogue
  change outside this item.
