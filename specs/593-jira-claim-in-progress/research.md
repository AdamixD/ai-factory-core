# Research: Jira In Progress from the GitHub claim, tracker-sync on events (#593)

Every decision of the feature grilling is in `spec.md`, Clarifications; this file records the design
choices the plan makes within them.

## D1 The state rule in `compute`

- **Decision**: in `of_issue` of `scripts/tracker_sync.py`, after the open-pull-request check, an open
  issue is In Progress when its number has a work branch on `origin` **or** it has at least one assignee
  and no label `intake`. Nothing else changes: the dropped row, the `T-`/`E` `done` rows and the closed
  issue are decided before `of_issue`, so the Done rules keep coming first, and a row's state is only
  the fallback.
- **Rationale**: one place computes the state of every row's issue and every Bug issue; the issues list
  the bot already reads (`GET /issues`) carries `assignees`, so no new GitHub call. The intake guard is
  defence in depth: intake issues are projected by their own loop and are not Bug or row issues, but an
  intake issue named by a row must not turn In Progress by its intake claim (ADR-0080).
- **Alternatives**: a separate pass after `compute` (two places for one table, rejected); counting only
  the maintainer's or a worker's login (the grilling chose any assignee).

## D2 The claim in `create-feature-branch.sh`

- **Decision**: after `git switch --create`, and not in `--dry-run`, the script runs
  `gh issue edit <N> --add-assignee @me` once. Success: the JSON output gains `"CLAIMED":true` and the
  text output a line `CLAIMED: @me`. Failure (no `gh` on `PATH`, not signed in, no remote, refused): a
  warning on stderr naming the reason and the command to run by hand, `"CLAIMED":false`, exit 0. The
  extension's version goes 0.1.1 → 0.2.0, its command text says the script claims; the extension is
  reinstalled with the pinned Spec Kit (`docs/tech.md`, "Work branches and spec directories") so
  `.specify/extensions/ai-factory/` and both integrations' skills match the source.
- **Rationale**: the branch is local work and must not depend on GitHub being reachable; the router and
  `stale-claim` make a missing or forgotten claim visible. `@me` is the `gh` account running the session,
  the lead's or a worker's alike (ADR-0109). `gh issue edit --add-assignee` is idempotent and keeps the
  other assignees.
- **Alternatives**: refuse the branch when the claim fails (blocks offline work, rejected); a separate
  claim step in each skill (several places to forget, rejected by the grilling: the branch-creating
  script claims).
- **Tests**: `scripts/tests/test_create_feature_branch.sh` puts a stub `gh` first on `PATH` that
  records its arguments and fails on request; the existing cases keep their exact JSON plus the new key.
  The stub also keeps the test from ever reaching GitHub from CI.

## D3 The end of a claim

- **Decision**: `scripts/withdraw.py` reads `assignees` with each issue it views; with `--yes`, after
  closing the pull requests and the issues, it removes the assignees of every issue it closed
  (`gh issue edit <N> --remove-assignee <a>,<b>`); the preview names the step. An issue that is already
  closed (action `record`, an intake issue handed over) keeps its assignees: its claim ended with the
  close, and an intake issue's assignee is its intake history. An abandonment is said in the chat; the
  skills tell the agent to run `gh issue edit <N> --remove-assignee @me`. A pause (`af-handoff`) keeps
  it.
- **Rationale**: closing already ends the claim for the bot (a closed issue never reaches the claim
  rule); removing the assignee keeps GitHub's own view honest and is what the grilling decided.
- **Alternatives**: a `--abandon` mode in `withdraw.py` (an abandonment closes nothing, so it is not a
  withdrawal; rejected as overreach).

## D4 Triggers and the relay

- **Decision**: the managed workflow gains `issues: types [opened, assigned, unassigned, closed,
  reopened]` and `pull_request: types [opened, reopened, ready_for_review, closed]`.
  - Job `profile` runs on every event but `pull_request` (`if: github.event_name != 'pull_request'`).
  - Job `jira` additionally requires `github.event_name != 'pull_request'`; its mode step maps `issues`
    to `project`; `pull_request` stays an error there (defence in depth).
  - A new job `relay` runs only on `pull_request`, only for a head in the same repository and not for
    Dependabot (whose token cannot dispatch): `permissions: contents: read, actions: write`, no secret,
    no `environment`. It checks out `develop` (`ref: develop`, `persist-credentials: false`), reads the
    profile with `python3 scripts/tracker_sync.py --print-tracker` (develop's reviewed code), and only
    for `jira` runs `gh workflow run tracker-sync.yml --repo "$REPOSITORY" --ref develop -f mode=project
    -f dry-run=false` with `GH_TOKEN` from `github.token`. No code of the pull request runs.
  - The one-writer `concurrency` group moves from the workflow to job `jira` (`group: tracker-sync`,
    `cancel-in-progress: false`), so a relay or a profile job never waits behind a bot run, and a relay
    run can never replace a pending bot run in the group.
- **Rationale**: ADR-0109 and the planning review: the token runs only `develop`'s reviewed code; a
  `workflow_dispatch` started with `GITHUB_TOKEN` does start a run (the documented exception), other
  events it causes do not, so the bot's own issue writes start no loop. `issues` runs start on the
  default branch (core: `develop`), which the Environment admits.
- **Alternatives**: `pull_request_target` (gives the token to runs for fork pull requests; rejected in
  ADR-0109); a relay that dispatches without reading the profile (an extra run per pull-request event in
  every product without the overlay); the profile job on the pull request's checkout (runs the pull
  request's code next to a job with `actions: write`; rejected for least privilege).
- **Tests**: `scripts/tests/test_tracker_sync_workflow.py`: the triggers and their types; no
  `pull_request_target`; the relay's permissions, no `secrets.`, no `environment:`, the `if` with the
  fork and Dependabot guards, the checkout of `develop`; the relay's step run in a shell with stubs
  (`tracker_sync.py` printing `jira` or `none`, `gh` recording its arguments): dispatches
  `workflow run tracker-sync.yml --repo … --ref develop -f mode=project -f dry-run=false` only for
  `jira`; the mode step maps `issues` to `project`; `concurrency` only on job `jira`.

## D5 The router's gate reads `develop`'s roadmap

- **Decision**: `compute_gates` in `scripts/factory_status.py`, for a `feat/` branch, parses
  `docs/roadmap.md` at `context.base` (`origin/develop`, else `develop`; `git show`), not the working
  tree. No roadmap there: "there is no docs/roadmap.md on develop: plan the feature with af-roadmap
  first"; issue missing: "issue #N is in no roadmap item on develop; land its row on develop with
  af-roadmap (a lean pull request) first". Without a base the gate `base-missing` already speaks, and
  the gate is not added. The edit stays inside the gate: other sessions edit `factory_status.py`.
- **Rationale**: an item has a ticket only when its row is on `develop` (the bot reads `develop`'s
  roadmap); a row only on the branch must not open the gate.

## D6 `stale-claim`

- **Decision**: `scripts/ci/check_consistency.py`:
  - `Report` gains `warnings: list[Drift]`; `as_json` adds `"warnings"`; the text output prints a
    `warning` line per finding; the exit code, the router's gate `consistency` and `release.py`'s
    refusal stay on `drift` only.
  - The issue listing adds the assignees' logins. Candidates: open issues with an assignee, no label
    `intake`, not of type Epic and not the issue of an `E` row.
  - Only when there are candidates, it reads the branches (`GET /repos/{o}/{r}/branches`, every page),
    the pull requests (`GET /pulls?state=all`, every page: number, state, merged, head, body) and, per
    candidate, its events (`GET /issues/{n}/events`): the claim's time is the latest `assigned` event of
    a current assignee.
  - A candidate with no work branch `<type>/<N>-…` and no open or merged pull request of the issue
    (head `<type>/<N>-…` or `Closes/Fixes/Resolves/Refs #N`, the rule of `withdrawal_rules.pulls_of`)
    whose claim is at least 5 working days old (Monday to Friday dates in UTC after the claim's date up
    to today) is `stale-claim`: subject `#N`, problem "assigned to @a for 7 working days with no work
    branch on origin and no pull request", fix "remove the assignee (gh issue edit N --remove-assignee
    @a) or start the work (core ADR-0109)".
  - `now` is a parameter of `find_drift` (tests pass it).
- **Rationale**: the decision says a warning that blocks nothing; reusing the drift's shape keeps the
  router and the dashboard readers simple; extra calls only when someone holds a claim.
- **Alternatives**: the timeline API (more data, same answer); counting from the issue's `updated_at`
  (any comment would reset it).

## D7 Docs and skills

`docs/tech.md` ("Bot `tracker-sync`": the state rule, the workflow and the relay; "Work branches and
spec directories": the claim; the consistency check: `stale-claim`), `docs/runbooks/jira-overlay.md`
(the trigger list, the claim, "When a ticket is Done" precedence, the default branch `develop`, the
schedule already running from `develop`), `AGENTS.md` (a worker's start covers the claim),
`stacks/common/template/AGENTS.md` (the same line for new products), `agents/af-worker.md`,
`skills/af-orchestrate` (branches only through the script, park keeps the claim),
`skills/af-handoff` (a pause keeps the claim, an abandonment removes it),
`skills/af-factory/references/withdrawal.md` (the assignees go), `skills/af-roadmap` (the row on
`develop` before the work). Generated copies come from `factory sync`.

## D8 Not breaking (ADR-0074)

Products receive the workflow, the bot and `withdraw.py`, `check_consistency.py` with their sync; a
product without the overlay makes no Jira call and dispatches nothing. A product with the overlay sees
tickets move to In Progress for assigned issues: a change of a computed state, not of an interface. The
title has no `!`; the description says `Not breaking:` with this reason if a breaking signal fires.
