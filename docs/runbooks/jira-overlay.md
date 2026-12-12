# Runbook: turning the Jira overlay on

A repository turns the Jira overlay on in `.factory/factory.yaml` (FR-49, ADR-0078). The bot
`tracker-sync` (`scripts/tracker_sync.py`, run by the managed workflow
`.github/workflows/tracker-sync.yml`) is then the only writer to the Jira project; CI and the
merge train never call Jira. Products link to this runbook; it lives only in core.

Three people take part. Only steps 1 and 2 need an administrator, once.

| Step | Who | What |
|---|---|---|
| 1 | Organisation administrator (admin.atlassian.com) | the service account "AI Factory" and its scoped API token |
| 2 | Project administrator (Jira) | the account in the project with an ordinary role; the 10 states, the types, the resolutions and the link type |
| 3 | Repository maintainer | the profile keys and the GitHub Environment `jira` |
| 4 | Repository maintainer | `bootstrap` until it reports no gap |
| 5 | Repository maintainer, optional | the people map, the secret `JIRA_PEOPLE`, so tickets carry their issue's assignee (section "People") |

## 1. The service account and its token

In admin.atlassian.com, Directory → Service accounts: create "AI Factory", give it access to
the Jira app of the site, then create an **API token with scopes**: app Jira, the classic scopes
`read:jira-work`, `write:jira-work` and `read:jira-user`, nothing else (no Confluence, no admin
scopes), and an expiry date. Hand the token to the maintainer over a channel that keeps no copy
(GR-SEC-003 if it leaks). A scoped token works only through the gateway
`https://api.atlassian.com/ex/jira/<cloudId>`, which the bot uses; it authenticates with Bearer,
or Basic with the account's e-mail when `JIRA_USER` is set (step 3).

A personal scoped token of a project member is a fallback for a short trial only (ADR-0078).

## 2. The Jira project

The project administrator:
- adds the service account to the project with an ordinary role that holds Browse projects,
  Create, Edit, Transition, Resolve and Link issues and Add comments, and no administration – and
  Assign issues once the repository maps its people (section "People");
- makes sure that Epic, Story, Task and Bug have these 10 states in their workflow (Initiative
  too, the recommended intake type; ADR-0079, ADR-0081): New, Refining, Ready for AI Intake Review,
  AI Intake Review, Approved Backlog, To Do, In Progress, In Review, Ready for Deployment, Done;
- keeps the default resolutions Done, Won't Do and Duplicate and the link type "Relates"
  (relates to / relates to);
- makes every transition into Done of those types resolve the ticket (ADR-0081, Bug #493): either
  a transition screen that holds the field Resolution (recommended: the bot then sets Done, Won't
  Do or Duplicate itself), or a post-function "Update issue field: Resolution = Done" (the bot then
  writes Won't Do and Duplicate into a comment). In a company-managed project: Project settings →
  Workflows → edit the workflow → the transition into Done → its screen or its post-functions,
  then publish. A team-managed project resolves a ticket in Done on its own.

## 3. The profile and the Environment

In `.factory/factory.yaml` (the rules are in `docs/tech.md`, "External tracker"):

```yaml
external-tracker: jira
jira:
  site: https://example.atlassian.net
  project: FIN
  label: af-invoices      # this repository's exact Jira label
```

The Environment `jira` holds the token and lets only `develop` and `main` use it (ADR-0078). It
changes the repository's settings: the maintainer runs this, or an agent on the maintainer's
explicit yes.

```bash
repo=<owner>/<repo>
gh api -X PUT "repos/$repo/environments/jira" --input - <<'JSON'
{"deployment_branch_policy": {"protected_branches": false, "custom_branch_policies": true}}
JSON
gh api -X POST "repos/$repo/environments/jira/deployment-branch-policies" -f name=develop -f type=branch
gh api -X POST "repos/$repo/environments/jira/deployment-branch-policies" -f name=main -f type=branch
gh secret set JIRA_TOKEN --env jira --repo "$repo"          # paste the token at the prompt
gh variable set JIRA_USER --env jira --repo "$repo" --body "<service account e-mail>"   # only for Basic
```

Check: `gh api "repos/$repo/environments/jira/deployment-branch-policies" --jq '.branch_policies[].name'`
prints `develop` and `main`. A dispatch from any other branch is refused by the Environment.

GitHub runs the issue events and the schedule on the repository's default branch, so it must be
`develop` or `main` (`gh api "repos/$repo" --jq .default_branch`); on any other default branch
those runs fail at the Environment and write nothing (ADR-0109).

A repository without `external-tracker: jira` needs none of this: the workflow's `Profile` job
sees the overlay is off and its `Jira` job never runs, so GitHub creates no Environment.

## 4. bootstrap

`bootstrap` checks the project before the bot writes to it: the states per issue type, the issue
types' hierarchy levels (Epic 1; Story, Task and Bug 0), the account's permissions, the
resolutions, the resolution on Done, the link type, the repository label's search and the token's
scope (a deliberately invalid write that Jira refuses, and a Confluence call that must be
refused). It writes nothing.

The resolution on Done needs a ticket: the bot cannot read a workflow, so for Epic, Story, Task and
Bug it reads the transition to Done of the newest ticket of that type outside Done. The field
Resolution there passes; without it, a resolved ticket of that type in Done (a post-function's
work) passes, and otherwise it is a gap naming the fix of step 2. A type with no such ticket is
"not checked", and the projection's alarm "Done without a resolution" catches it at the first
move; create a ticket of each type by hand before `bootstrap` to check it up front. Tickets with
the repository label in Done without a resolution are a gap too: section "Resolving tickets in
Done".
It stops with a list of gaps; fix them in Jira (step 2) and run it again. Warnings (Initiative
without the states, an account with administration rights) do not stop it.

In the workflow, after steps 1–3:

```bash
gh workflow run tracker-sync.yml --repo "$repo" --ref develop -f mode=bootstrap -f dry-run=false
gh run watch --repo "$repo" "$(gh run list --repo "$repo" --workflow tracker-sync.yml --event workflow_dispatch --limit 1 --json databaseId --jq '.[0].databaseId')"
```

The report is in the run's summary. Locally, from a clone of the repository (core's own trial:
"Core's own trial (T-50)" below):

```bash
read -rs JIRA_TOKEN && export JIRA_TOKEN      # not in the shell history
python3 scripts/tracker_sync.py --mode bootstrap --dry-run --root .   # reads only; the write probe "not checked"
python3 scripts/tracker_sync.py --mode bootstrap --root .
unset JIRA_TOKEN
```

Exit code 0: no gap; 1: gaps; 2: a configuration, usage or connection error (the message names
it). `--json` prints the report for a script.

## Core's own trial (T-50)

The trial of the overlay runs on ai-factory-core itself (the maintainer, 2026-12-09; roadmap T-50,
specs 430 and 480): the Jira Free site `https://af-site.atlassian.net`, the company-managed project
`AF` (the 10 states of ADR-0081, Initiative, the intake filter) and the label `af-core`. Core's
`.factory/factory.yaml` names them. It is turned on in three stages:

| Stage | Item | What runs |
|---|---|---|
| 1 | T-54 (spec 430), done | `bootstrap`, dry-run first, from a clone on the maintainer's machine |
| 2 | T-70 (spec 480), done | mode `project` and `full` through core's `.github/workflows/tracker-sync.yml`, with the Environment `jira` of step 3 |
| 3 | T-70 (spec 480), done | the intake gate: the same workflow holds it, so it starts with stage 2 |

Core's workflow is a copy of the managed `stacks/common/managed/tracker-sync.yml` that `factory sync`
generates from `managed-copies:` of `.factory/factory.yaml` (ADR-0098): edit the managed file and run
`uv run generator/factory_sync.py`, or CI `Generated files` fails. It is
core's only caller of Jira; CI and the merge train still never call Jira (ADR-0078).

**Stage 1**, from the root of an up-to-date clone of core (`develop`), once the token of step 1
exists (or, for a short trial only, a personal scoped token; ADR-0078):

```bash
read -rs JIRA_TOKEN && export JIRA_TOKEN      # paste the token; not in the shell history
export JIRA_USER=<account e-mail>             # only when the token needs Basic (step 1)
python3 scripts/tracker_sync.py --mode bootstrap --dry-run --root .
unset JIRA_TOKEN JIRA_USER
```

The dry-run reads `AF` and sends no write: the write probe is reported "not checked". Exit 0: no
gap; 1: gaps – fix them in Jira (step 2) and run it again; 2: a configuration, usage or connection
error (the message names it). Then run the same command without `--dry-run`: it still writes
nothing to Jira, but sends the deliberately invalid write that checks the token's scope. Keep the
token out of chat, issues and commits (GR-SEC-001; GR-SEC-003 if it leaks).

**Stages 2 and 3: the merge of T-70.** The push of the merge into `develop` runs mode `project`,
and with an empty register `project` creates a ticket for every roadmap row (Done too) and every
Bug issue at once. The maintainer looks at those writes before they happen:

1. Before the merge, the maintainer runs the first projection as a dry-run from the branch of T-70
   (a clone with `main`, `develop` and the tags):
   ```bash
   git fetch origin --tags
   read -rs JIRA_TOKEN && export JIRA_TOKEN
   GH_TOKEN="$(gh auth token)" python3 scripts/tracker_sync.py --mode full --dry-run --root .
   unset JIRA_TOKEN
   ```
   It lists the planned writes and sends none; `--json` gives them to a script.
2. Before the merge, the maintainer, as the repository's administrator, opens Settings →
   Environments → `jira`, ticks "Required reviewers" and names themself. Every run of the job
   `Jira` then waits for approval.
3. After the merge, the run of the push waits: the maintainer opens it in Actions, compares it
   with step 1 and approves it ("Review deployments"), or rejects it and dispatches a dry-run first
   (`gh workflow run tracker-sync.yml --repo AdamixD/ai-factory-core --ref develop -f mode=full -f dry-run=true`).
4. After the first projection succeeds, the maintainer removes the required reviewer, so later
   pushes and dispatches (and, from the release that brings the workflow to `main`, the schedule)
   run unattended.

**The schedule and the default branch.** GitHub runs a `schedule` (and an issue's event) only from
the default branch. Core's default branch is `develop`, so the hourly `full` runs from `develop` since
T-70's merge, as the issue events do since US-54; no release is needed for either. A dispatch with
`--ref develop` works once the
workflow has run on `develop` (the push of T-70's merge registered it): before that run
`gh workflow run` answers 404. `bootstrap` writes nothing to Jira (section "4. bootstrap"), so the
maintainer may run it locally from an up-to-date clone instead of dispatching it, best before
approving the first projection:

```bash
read -rs JIRA_TOKEN && export JIRA_TOKEN
python3 scripts/tracker_sync.py --mode bootstrap --root .    # no --dry-run: the scope probe runs
unset JIRA_TOKEN
```

Then T-50 itself: the intake, triage and withdrawal scenarios and a few transitions of tickets that
ordinary work makes, without a manual fix or a duplicate ticket (the maintainer, 2026-12-10). Each
step of a scenario needs a run; without waiting for a push, the maintainer or the agent working
with them dispatches one:

```bash
gh workflow run tracker-sync.yml --repo AdamixD/ai-factory-core --ref develop -f mode=project -f dry-run=false
```

### Result of the trial (2026-12-10)

- `bootstrap`: no gap, from the maintainer's clone before the first projection and dispatched in
  Actions on `develop` after it (run 48537739137: the platform account, `AF` company-managed, the 10
  states per type, the write probe refused, the Confluence call refused).
- The first projection: the local `full --dry-run`, then the push run of T-70's merge, approved by
  the maintainer, who then removed the required reviewer from the Environment `jira`: 153 Refs (120
  roadmap rows, 33 Bug issues), one ticket each (`AF-2`…`AF-154`), no alarm. Read back from Jira
  with a read token, every Ref has exactly one ticket with the label `af-core`, the type and the
  state the repository computes; a dispatched `full --dry-run` after it planned no write.
- Intake: a ticket (Initiative, `af-core`) in "Ready for AI Intake Review" became intake issue #492,
  the ticket moved to AI Intake Review; `af-intake` claimed the issue and fetched the ticket.
- Triage: #492 classified as a defect yielded Bug #493 (`From #492`); the next run moved the intake
  ticket to Done, created the Bug's ticket in To Do and linked it "relates to" the intake ticket.
- Withdrawal: a second test ticket's intake issue #494, withdrawn in the chat (`scripts/withdraw.py`),
  closed as not planned; the next run moved its ticket to Done with the comment "Resolution: Won't
  Do".
- Transitions of ordinary work (the maintainer: observe them on the pull requests of T-72 and of
  this record): the push run of T-72's merge (PR #496, run 48540163265) created T-72's ticket and
  moved it to Ready for Deployment under T-72's own rule, while the Done tickets of T-56, T-57, T-59
  and T-65 stayed Done (Done is monotonic). With this record's draft pull request #498 and T-68's
  pull request #499 open, a dispatched `project` run (48540400559) moved both tickets to In Review:
  a draft counts as an open pull request, and In Progress was skipped because the branch and the
  pull request both existed before the run. The states after this record's merge are watched in
  the observation after the trial (ADR-0078; a manual fix or a duplicate there is a Bug under E8).
- Nine runs, no manual fix, no duplicate ticket.

Findings:
- Every ticket the bot moved to Done has no resolution: `AF`'s transitions take no fields, and for
  the resolution Done the bot writes no comment; `bootstrap` does not detect it (Bug #493; a Bug
  has no parent issue, ADR-0040). Until it is fixed, Jira counts those tickets as unresolved.
  Fixed by #493: `bootstrap` reports the gap, and a move to Done that stays unresolved gets a
  comment and an alarm. The 115 tickets are the maintainer's correction in Jira: step 2's fix,
  then section "Resolving tickets in Done".
- A personal scoped read token needs Basic: without `JIRA_READ_USER` Jira answers 401 to every
  call (section "Your own read token").

Not a finding: `AF` has no versions yet, so Done tickets with code have no fixVersion. That is the
documented setup (section "Release versions"): the project administrator creates a version for each
release that should carry one, and a later `full` run adds it.

## Your own read token

Agents in the chat read Jira only, never write (ADR-0078, FR-57): `scripts/tracker_read.py` resolves a
key to its issue or row, fetches an intake ticket's comments and attachments into a cache outside the
repository (`~/.cache/ai-factory/intake/<owner>/<repo>/<KEY>/`), compares it before the pull request,
and shows the bot's report. It uses your own token, never the bot's `JIRA_TOKEN`:

1. At id.atlassian.com → Security → API tokens, create an **API token with scopes**: app Jira, the
   classic scopes `read:jira-work` and `read:jira-user` only, and an expiry date. A token that can
   read only cannot write even when an agent errs.
2. In the shell that runs the agent, without the shell history:
   ```bash
   read -rs JIRA_READ_TOKEN && export JIRA_READ_TOKEN
   export JIRA_READ_USER=<your Atlassian e-mail>     # Basic; a scoped token sent as Bearer gets 401
   python3 scripts/tracker_read.py ref AF-1           # exit 0 registered, 3 not registered, 2 not read
   ```
Never paste the token into the chat, an issue or a file (GR-SEC-001; GR-SEC-003 if it leaks). Without
it everything still works: the router falls back to the `intake` issue holding a key, an intake session
works from the issue's block, and `af-pr` notes "Jira snapshot: not compared". `python3
scripts/tracker_read.py clean` deletes this repository's cache; the caches of closed intake issues go
at the next `fetch` or `compare`.

"Check Jira" in the chat runs `python3 scripts/tracker_read.py check`: with write access to the
repository it dispatches `tracker-sync` in mode `full` on `develop`, waits and prints the report.

## After bootstrap

The workflow runs mode `project` (ADR-0078, ADR-0109, ADR-0110):

- after every push to `develop` and `main`, through its job `Relay`: the push run itself holds no
  secret and never waits for a bot run; it dispatches the workflow in mode `project` on the pushed
  branch. So the merge train, which counts push runs, never stops on a bot run that GitHub cancelled
  in the queue (Bug #619), and a Jira outage or alarm never reddens `develop`;
- on an issue's event: opened, assigned, unassigned, closed, reopened;
- on a pull request's event (opened, reopened, ready for review, closed), through its job `Relay`:
  without any secret it dispatches the workflow in mode `project` on `develop`, so the token only
  ever runs the reviewed code of `develop`; a pull request from a fork or from Dependabot dispatches
  nothing (the next push or the hourly run carries it), and before the workflow exists on `develop`
  the dispatch fails with 404 and the relay run is red. A relay tries its dispatch three times, 10 s
  apart, before its run fails; rerun it, or wait for the hourly run;

`full` hourly from Monday to Friday 06:17–16:17 UTC, and any mode when dispatched (`-f mode=full`,
`-f dry-run=true` to see the writes first). One bot run writes at a time; GitHub keeps the latest
waiting run, which projects the state as it is when it starts. What the projection computes and
writes is in `docs/tech.md`, "Bot `tracker-sync`" (spec 429).

### In Progress: the claim

An issue someone has claimed – at least one assignee, anyone – is In Progress while it has no open
pull request, whatever its roadmap row says (FR-65, ADR-0109); the work may still live only in a local
session. The script that creates a work branch (the specify hook, the lean `docs/` and the fix path)
claims the issue for the person running it, `gh issue edit <N> --add-assignee @me`, in a worker too;
on a failure it warns and names that command. A pause keeps the claim; a withdrawal and an
abandonment remove it (`gh issue edit <N> --remove-assignee <login>`); closing the issue ends it.
`python3 scripts/ci/check_consistency.py` warns of a claim 5 working days old with no branch on GitHub
and no pull request (`stale-claim`; it blocks nothing). An item gets its ticket when its row is on
`develop`, so `af-roadmap` lands a new row on `develop` before its work starts, and the router refuses
a `feat/` branch whose row is only on the branch.

A ticket moved by hand in Jira is moved back by the next `full` run, as every manual move is
(ADR-0081, the fuse in "Alarms"): assign or unassign the issue on GitHub instead. With the people
map, the assignment also becomes the ticket's assignee (section "People").

### People: the ticket's assignee

With the secret `JIRA_PEOPLE` in the Environment `jira`, a ticket carries the assignee of its
GitHub issue (spec 624, ADR-0114, CR-029): the Jira account of the first assignee whose login the map names and whose
account the bot can resolve, or nobody. It applies to every ticket of a roadmap row with an issue and
of a Bug issue, Done included; an intake ticket's assignee is the intake claim and is never written
(ADR-0080), and a row without an issue has no assignee to mirror. Without the secret (or with
`{}`) the bot writes no assignee and does not need Assign issues.

The platform account then needs two more permissions, given once by an administrator: the project
permission **Assign issues** (step 2), and – for e-mail entries – the global permission **Browse
users and groups** (Jira settings → System → Global permissions; grant it to the account or a group
it is in). Without the second, Jira answers every user search with nothing, so every e-mail would be
"not found"; a map of accountIds only does not need it. `bootstrap` checks both.

The map holds, per GitHub login, the person's **organisational e-mail** – the account that holds the
organisation's subscription (the Copilot seat) and logs into Jira – or their Jira **accountId**. It
stays out of the repository and out of every log: an e-mail is personal data, and the bot never
prints, logs or stores one (GR-SEC-004); its register keeps only the resolved accountId and a short
fingerprint of the value.

**Why a secret, never a variable** (#673, ADR-0118): GitHub prints a step's environment in the
run's log and masks only secrets. A variable `JIRA_PEOPLE` passed to the bot printed the whole map,
e-mails included, in the log of every run – in a public repository, for anyone to read. A secret is
printed as `***`, and the bot also registers each value of the map as a mask, because GitHub masks a
JSON secret only whole. The workflow never reads a variable `JIRA_PEOPLE`; it only passes whether one
exists, and while one does, every run warns that it is ignored and unsafe.

**Set the map** (the maintainer, in their own terminal – never in a chat, GR-CHAT-006; it changes
the repository's settings):

```bash
repo=<owner>/<repo>
gh secret set JIRA_PEOPLE --env jira --repo "$repo"    # paste the map at the prompt, on one line:
# {"<github-login>": "<organisational e-mail>", "<other-login>": "<Jira accountId>"}
gh secret list --env jira --repo "$repo"               # JIRA_PEOPLE is listed; its value is never shown
gh workflow run tracker-sync.yml --repo "$repo" --ref develop -f mode=bootstrap
```

A secret cannot be read back: keep the map's source where your organisation keeps such data (not in
the repository) and check what GitHub holds with `bootstrap`, whose check "People" names the mapped
logins. The whole map is one JSON object: to add, change or remove a person, set it again with every
entry. A changed value is resolved again; a login removed from the map is unmapped from the next
run, so the tickets of its issues lose their assignee. A malformed map (not JSON, a key that is not
a GitHub login, a value that is neither an e-mail nor an accountId, a login twice in any case) stops modes
`project` and `full` before any Jira call and is a gap of `bootstrap`; the message names the login,
never the value.

`bootstrap` then checks Assign issues and every person: exactly one active Jira account for the
e-mail (`GET /user/search`) that the project can assign (`GET /user/assignable/search`), or, for an
accountId, that the project can assign it. Its check "People" names each login that fails:

- *no Jira account found* – the platform account lacks Browse users and groups (`bootstrap`'s
  permission check names it), Jira hides the person's e-mail from the search (their profile's
  privacy settings) or no account has it. Map their accountId instead: in Jira, open the person's
  profile (People → the person); the accountId is the last part of the profile's URL
  (`…/jira/people/<accountId>`). Or ask a Jira administrator (admin.atlassian.com → Directory →
  Users → the user).
- *more than one Jira account matches* – map the accountId of the right one.
- *cannot be assigned issues* – the person lacks the project permission Assignable user (their
  role in the project), or the accountId does not exist.

**Move from a variable** (a repository that set the map as a variable before #673): after the sync
that brings the fix the bot no longer reads it, and every run warns *a variable JIRA_PEOPLE exists*.
Set the secret as above, then delete the variable, and the logs of runs that printed it:

```bash
gh variable delete JIRA_PEOPLE --env jira --repo "$repo"   # without --env where it was set on the repository
gh run list --repo "$repo" --workflow tracker-sync.yml --limit 200 --json databaseId,createdAt
gh api -X DELETE "repos/$repo/actions/runs/<run id>/logs"  # each run of job jira since the variable was set
```

The logs of a public repository are public until deleted; `bootstrap` then reports the check "People"
without the warning.

The projection writes a ticket's assignee only when the computed one changes: assigning,
unassigning or reassigning the issue on GitHub, or a change of the map. A person's change of the
assignee in Jira stays until then – no tug of war (ADR-0081). The first run with the map sets the
assignee where GitHub names a mapped person and never clears an assignee set by hand. An assignee
login that the map does not name, or that the bot cannot resolve, gives one warning per run naming
the login; a write Jira refuses gives a warning and is tried again by the next run.

### The first projection

The first run creates a ticket for every roadmap row (the Done section too) and every Bug issue,
and moves each to its state: in a repository with a long history a few minutes and many
notifications to watchers of the project. Look at it first, then run it:

```bash
gh workflow run tracker-sync.yml --repo "$repo" --ref develop -f mode=full -f dry-run=true
gh run download --repo "$repo" -n tracker-sync-report "$(gh run list --repo "$repo" --workflow tracker-sync.yml --event workflow_dispatch --limit 1 --json databaseId --jq '.[0].databaseId')"
jq '.actions, .planned | length' tracker-sync-report.json
gh workflow run tracker-sync.yml --repo "$repo" --ref develop -f mode=full -f dry-run=false
```

A local dry-run reads the same (a clone with `main`, `develop` and the tags; `GH_TOKEN` with read
access to the repository's issues and pull requests):

```bash
JIRA_TOKEN=… GH_TOKEN="$(gh auth token)" python3 scripts/tracker_sync.py --mode full --dry-run --root .
```

A run interrupted at any point (a timeout, a Jira outage) is finished by the next one; it never
creates a second ticket for a roadmap row or an issue.

### The description

A ticket's description is its issue's body, formatted as on GitHub, then a rule and a footer naming
the issue (spec 523, FR-62, ADR-0102); a roadmap row without an issue shows its Item and Notes. The
repository owns it: edit the issue, and the next run (`project` after a push, or the hourly
`full`) rewrites the description; nothing is written while the body is unchanged.

A person who edits the description in Jira gets their text back as a comment on the ticket, and
the description is restored. After two restores within 7 days a third edit stays and raises the
fuse alarm below, so a Jira automation that rewrites descriptions cannot loop; a change of the
issue body is still written, the edit again kept as a comment. Intake tickets (below) keep the
person's description.

An issue body has at most 30,000 characters (the issue forms say so; `af-roadmap` and `af-triage`
paraphrase long material and link it). A longer body is never cut: the ticket keeps its last
description (a new ticket says "The issue body is over 30,000 characters; read it on GitHub."),
every run warns, and `python3 scripts/ci/check_consistency.py` lists the issue (`long-body`, a
drift that blocks the stage and the release until the body is shortened).

The first run of any mode after a repository gets this bot version (core v0.4.0) – usually the
`project` run after the merge of the sync pull request into `develop` – writes every registered
ticket's description once; a description that is neither empty nor exactly the bot's old sentence
becomes a comment first (so does one a lost register leaves: whether a person edited it cannot be
told). The workflow runs that
bot only after the merge, so to see the writes before it, run the local dry-run above in a checkout
of the sync branch.

### When a ticket is Done

The rules apply in this order (ADR-0081, ADR-0094, ADR-0109): the Done rules below; an open pull
request (a draft too) → In Review; a work branch on `origin` or a claim → In Progress; the row's state
(`ready` → To Do, `planned` → Approved Backlog; a Bug: To Do).

A ticket is Done when its work is on `main`, whatever its type (ADR-0081, ADR-0094): a Story, a Bug
and a Task whose issue has a merged pull request into `develop` or `main` (a docs-only one too) wait
in Ready for Deployment while the last one is only on `develop`, and turn Done with the release's
fixVersion once it is on `main`; before the first `v*` tag they are Done at once. For a Task the
roadmap row `done` stands in for the closed issue, so the release Task waits for the release merge
too; after a patch release after a hotfix (ADR-0085) the release-prep pull request stays on
`develop`, so that release Task waits for the next release and gets its fixVersion. A Task without
a merged pull request is Done when its row is `done`. An Epic whose row is
`done` waits in Ready for Deployment while one of its items does.

Done never goes back. A Task's ticket that a run before this rule (core before T-72, a product
before its sync) set Done for unreleased work stays Done; it gets its fixVersion with the run after
the release, and the difference ends there.

### Release versions

The bot adds a ticket's fixVersion only from a Jira version that already exists, named like the
release tag (`v0.4.0`) or without its `v` (`0.4.0`); it never creates one. The project
administrator (or a member with the permission) creates the version for a release; the next
`full` run adds it to the tickets that the release made Done.

### Alarms

A run with an alarm fails (red in Actions, with GitHub's failure notification), prints one error
annotation per alarm and lists them in the job summary and in the artifact `tracker-sync-report`,
which the router reads. Every run lists every open alarm.

The report of a `project` or `full` run also lists the register's `tickets` (Ref → key and the
state the bot last set). The dashboard reads them from the newest bot run to show each item's Jira
key; when that run's artifact is missing or expired, or the run was a `bootstrap`, Work and Delivery
say "Jira keys: <reason>" until the next run (spec 621, ADR-0116).

| Alarm | What to do |
|---|---|
| fuse: a ticket moved by hand again after two corrections within 7 days | find who or which Jira rule moves it; the bot corrects it again after the date in the alarm |
| fuse: the description of a ticket edited in Jira again after two restores within 7 days | find who or which Jira rule edits it; change the issue body instead – the bot restores the description after the date in the alarm, or at once when the body changes |
| no path of transitions from X to Y | move the ticket by hand, or let the project administrator add the transition |
| left Done but keeps the resolution | clear the resolution in Jira; the workflow does not clear it when leaving Done |
| Done without a resolution | the transition to Done takes no resolution and the workflow sets none: step 2's fix, then section "Resolving tickets in Done" for the tickets it left; the bot already wrote the resolution into a comment |
| a ticket carries the label but is registered to another repository | the label is not unique: give one of the repositories another `jira.label` (ADR-0079) |
| a registered ticket that Jira does not return | it was deleted or moved; the bot does not re-create it – restore it in Jira, or remove its registration (the chat flows of US-37 and US-40) |
| an intake issue's markers are gone | someone edited the body; put back `<!-- jira:start KEY -->` … `<!-- jira:end -->` (any text between them) and the next run refills the block |
| GitHub dropped the label `intake` on a new issue | the workflow's token lacks `issues: write` or push access: fix the job's permissions and add the label by hand |
| Jira refused to create or edit a ticket | read the message; usually a gap `bootstrap` reports (a type, a field, a permission) |

### Resolving tickets in Done

Tickets the bot moved to Done before the workflow resolved them (step 2) stay unresolved: the bot
never leaves Done, so it cannot resolve them, and `bootstrap` reports them as a gap. The project
administrator corrects them once in Jira, after step 2's fix:

1. Find them (Filters → Advanced issue search):
   `project = <KEY> AND labels = <label> AND status = Done AND resolution IS EMPTY`.
2. The ones the bot computed as not Done carry its comment "Resolution: Won't Do (…)" or
   "Resolution: Duplicate (…)": add `AND comment ~ "\"Resolution: Won't Do\""` (or `Duplicate`)
   to find them, and correct them first, with that resolution.
3. Bulk change (⋯ → Bulk change) the rest: Edit issues, the field Resolution set to Done, with
   "Send mail for this update" unticked. The field must be on the project's edit screen; if Bulk change does
   not offer it, add Resolution to the edit screen for the correction (Project settings → Screens)
   and remove it afterwards, so people cannot set a resolution outside Done.
4. Run `bootstrap` (section 4): the gap is gone when no ticket is left.

Core's project `AF` after the trial (2026-12-10): 115 tickets with `af-core`; the bot's comments
name the few that are Won't Do.

### Intake from Jira

A person writes a ticket in the project (the recommended type is Initiative, Task as the fallback),
sets exactly one repository label (`af-<product>`) and moves it to "Ready for AI Intake Review".
The next run of that repository's bot (at most an hour in working hours, or at once with
`gh workflow run tracker-sync.yml --repo "$repo" --ref develop -f mode=project`) creates one issue
with the label `intake` and the ticket's text, labels the ticket `intake` and moves it to AI
Intake Review. Until someone is assigned to the issue (the intake session claims it), edits of the
ticket reach the issue; afterwards each change gives one comment on the issue. When the intake
issue closes (handed over, withdrawn or a duplicate), the ticket is Done.

The technical labels (ADR-0083) are the same in Jira and GitHub: `intake`, `wrong-product` and
`outside-repo`. A ticket in "Ready for AI Intake Review" with no repository label, several, or one
that matches no repository whose bot has run is listed as a warning in every run of every
repository of the project and gets no write: fix its labels, or set `outside-repo` when it belongs
to no repository.

**Not this product.** In the chat ("issue #12 belongs to another product"), `af-intake` checks the
write access, asks for the reason, comments it on the issue (`Not this product: <reason>`), labels
the issue `wrong-product` and closes it as not planned. The next run releases the ticket: no
registration, no repository label, the label `wrong-product`, state Refining and a comment with
the reason. Set the right `af-…` label and move it to "Ready
for AI Intake Review"; that repository's bot takes it and removes `wrong-product`.

**Label migration** (from the core release with spec 435): the GitHub label of an intake issue is `intake`, no
longer `af-intake`. A repository with issues labelled `af-intake` renames it once; the issues
keep the label:

```bash
gh label edit af-intake --name intake --repo "$repo"
```

### Changing the label

Changing `jira.label` in the profile makes the next run replace the old label with the new one
on every ticket of the register; no comment is written. A person who removes or changes the label
on a ticket gets it back with one comment (ADR-0079).
