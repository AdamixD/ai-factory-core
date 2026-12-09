# Implementation Plan: `tracker-sync` projection, modes `project` and `full`

**Branch**: `feat/429-tracker-sync-projection` | **Date**: 2026-12-09 | **Spec**: [spec.md](spec.md)

## Summary

`scripts/tracker_sync.py` (US-35) gets the projection. A run of `project` or `full` reads the
repository – the roadmap rows of `develop`, the issues and pull requests from the GitHub REST API,
ancestry, branches and tags from the local git history – and computes, for every `E`, `US-`, `T-`
row and Bug issue (its Ref), the ticket's type, summary, state, resolution and fixVersion. It
reads the register (a property of the platform account) and the tickets that carry the repository
label (one paged search), reconciles them, creates the missing tickets with their registration in
the creating call and their Ref remote link, and moves each ticket whose computed state differs
– `project` only where the register differs, `full` for every ticket – through the available
transitions, with the fuse for manual moves. Label ownership and uniqueness, alarms in the run
report (exit 1) and the dry-run complete it. The fake Jira grows a ticket store and a workflow;
a new fake GitHub and temporary git repositories drive the scenarios; the pinned OpenAPI extract
grows by the new operations (upstream unchanged, same sha256).

## Technical Context

**Language/Version**: Python 3.11+ standard library (`urllib.request`, `json`, `subprocess` for
`git`, `hashlib`, `http.server` in the fakes); GitHub Actions YAML

**Primary Dependencies**: none at run time; `git` on the runner and in a maintainer's shell

**Storage**: Jira only: the ticket property `ai-factory` and the register (user properties of the
platform account, 32 KB per value); the repository is never written

**Testing**: `python3 -m unittest discover -s scripts/tests -p 'test_*.py'` (fake Jira validated
against the pinned extract, fake GitHub, temporary git repositories)

**Target Platform**: GitHub-hosted `ubuntu-latest` (the workflow's Jira job); a maintainer's shell
with `--dry-run`

**Project Type**: CLI script + managed workflow

**Performance Goals**: a `project` run without changes: 2–4 GitHub listings, 1 register read, 1
label search, no write; the first run of a repository with ~150 Refs: ~5 Jira calls per Ref, a few
minutes, inside the job's 30-minute timeout

**Constraints**: no LLM, no commit, one writer (Jira only), ordinary project permissions, no secret
in output (GR-SEC-001, GR-SEC-004), every Jira request an operation of the pinned extract, every
step idempotent (an interrupted run is finished by the next one)

**Scale/Scope**: hundreds of Refs per repository (core: ~130 rows, a handful of Bug issues)

## Constitution Check

| Principle | Result |
|---|---|
| I. Spec Kit path | Pass – full path (`scripts/`, `stacks/common/managed/`) |
| II. `docs/` living state | Pass – `docs/tech.md`, `docs/architecture.md`, `docs/structure.md`, `docs/runbooks/jira-overlay.md` and the roadmap row in the same pull request |
| III. Stable IDs | Pass – no new ID; cites FR-49, ADR-0078, ADR-0079, ADR-0081, ADR-0043, ADR-0074 |
| IV. No fork of Spec Kit | Pass – nothing under `.specify/` changes |
| V. One source, two agents | Pass – no skill, agent or generated file changes |
| VI. Guardrails are checks | Pass – no `MUST` rule changes; ADR-0081's Confirmation scenarios become tests |
| VII. Decisions recorded | Pass – ADR-0079, ADR-0081 (accepted) and the spec's Clarifications; the register layout, the path search and the fake's workflow are implementation choices inside them |
| VIII. English | Pass |

## Design

### Decisions from research

- **Registration in the creating call**: `POST /rest/api/3/issue` takes `properties`
  (`IssueUpdateDetails.properties`, `EntityProperty` key/value), so the ticket is registered
  atomically. Entity properties are not searchable by JQL without an app, so the bot finds its
  tickets by the label search and reads the property with the search's `properties` parameter
  (`SearchAndReconcileRequestBean.properties`, up to 5 keys).
- **Register**: `GET/PUT /rest/api/3/user/properties/{propertyKey}?accountId=` – the calling
  account may read and write its own properties without an administrator; a value is at most
  32768 bytes (the pinned description), hence the split.
- **Remote link**: `POST /rest/api/3/issue/{key}/remotelink` with a `globalId` creates or replaces
  ("createOrUpdateRemoteIssueLink"), so writing it again is harmless.
- **Transitions**: `GET …/transitions?expand=transitions.fields` lists only the transitions from
  the current status and says whether `resolution` is a field of the transition screen;
  `POST …/transitions` with `transition.id` and, when it is a field, `fields.resolution.name`.
  The workflow graph itself needs an administrator, so the bot walks it (below).
- **fixVersion**: `GET /rest/api/3/project/{key}/versions` (Browse projects), added with
  `PUT /issue/{key}` and `update.fixVersions[].add.id`.
- **GitHub**: `GET /repos/{o}/{r}/issues?state=all&per_page=100` returns issues with `type`
  (issue types) and `state_reason`, and pull requests (skipped there, marked `pull_request`);
  `GET /repos/{o}/{r}/pulls?state=all&per_page=100` gives `head.ref`, `base.ref`, `body`,
  `merged_at`, `merge_commit_sha`; paging by the `Link` header. Both need only read access.
- **Roadmap of `develop`**: `git show <develop ref>:docs/roadmap.md`, so a run after a push to
  `main` (whose roadmap may be older) computes the same rows; the working tree is the fallback when
  no `develop` ref exists (a local dry-run in a fresh clone).
- **Upstream unchanged**: the file fetched again on 2026-12-09 has the pinned sha256
  `eee1376c…fd1ef`; the refresh only adds operations and their schemas.

### `scripts/tracker_sync.py` (extended, managed)

New `OPERATIONS` (all classic scopes `read:jira-work` / `write:jira-work`, none deprecated):

| Name | Method and path | Kind |
|---|---|---|
| `get_issue` | `GET /rest/api/3/issue/{issueIdOrKey}` | read |
| `edit_issue` | `PUT /rest/api/3/issue/{issueIdOrKey}` | write |
| `transitions` | `GET /rest/api/3/issue/{issueIdOrKey}/transitions` | read |
| `do_transition` | `POST /rest/api/3/issue/{issueIdOrKey}/transitions` | write |
| `add_comment` | `POST /rest/api/3/issue/{issueIdOrKey}/comment` | write |
| `remote_link` | `POST /rest/api/3/issue/{issueIdOrKey}/remotelink` | write |
| `set_issue_property` | `PUT /rest/api/3/issue/{issueIdOrKey}/properties/{propertyKey}` | write |
| `get_user_property` | `GET /rest/api/3/user/properties/{propertyKey}` | read |
| `set_user_property` | `PUT /rest/api/3/user/properties/{propertyKey}` | write |
| `versions` | `GET /rest/api/3/project/{projectIdOrKey}/versions` | read |

Structure (one file, sections):

1. **HTTP**: the retry loop of `Jira._send` becomes a module function `_request(...)` shared by
   the Jira and GitHub clients (same bounds, `Retry-After`, no token in messages).
2. **GitHub source** (`GitHub`): repository `owner/name` from `GITHUB_REPOSITORY` or the `origin`
   remote; API base from `GITHUB_API_URL` (default `https://api.github.com`); token from
   `GITHUB_TOKEN` or `GH_TOKEN` (missing → exit 2 before any Jira call); `issues()` and `pulls()`
   paged.
3. **Git** (`Git`): `ref(name)` = `refs/remotes/origin/<name>` or `refs/heads/<name>`;
   `is_ancestor(sha, ref)` (`git merge-base --is-ancestor`, exit 1 = no, other = `TrackerError`
   "the history is incomplete: check out with fetch-depth 0"); `first_tag(sha)` (`git tag --list
   'v*' --contains <sha> --sort=v:refname`, first); `released()` (any `v*` tag); `branches()`
   (short names of local and `origin` branches); `roadmap()` (above). No `main` ref → exit 2.
4. **Roadmap rows**: a parser of the tables under `## ` headings with the columns of
   `check_roadmap.py` (`ID | Item | FR | After | State | Issue | Notes`): ID, item, state, issue
   number, section, and the Epic of an item (the nearest `E` row above it in the same table). A
   duplicate ID is a warning (the first wins). A test keeps it equal to `check_roadmap.py`'s
   reading of `docs/roadmap.md`.
5. **Computation** (`compute(...) -> dict[Ref, Desired]`), `Desired = (type, summary, state,
   resolution, version)`:
   - pull requests of issue N: merged into `develop` or `main`, or open, whose head is
     `<type>/N-…` (the branch types of GR-GIT-003) or whose body matches the closing keywords
     (the pattern of `check_roadmap.py`'s `CLOSING`, mirrored; a test keeps them equal);
   - an open issue: an open pull request → In Review; a branch `<type>/N-…` → In Progress;
     otherwise the row's state, or To Do for a Bug issue;
   - a closed issue: `not_planned` → Done (Won't Do); `duplicate` → Done (Duplicate); completed →
     no merged pull request → Done; no `v*` tag yet → Done; last merged pull request (by
     `merged_at`) an ancestor of `main` → Done with the version of `first_tag`; otherwise Ready for
     Deployment;
   - a row: `dropped` → Done (Won't Do); a `T-` row `done` → Done; with an issue → the issue's
     rule (a closed issue decides; an open one maps as above, a `done` row with an open issue → In
     Progress); without an issue → `done` → Done, otherwise the map `planned`, `deferred`,
     `needs-clarification` → Approved Backlog, `ready` → To Do, `in-progress` → In Progress;
   - an `E` row: its own state by the map, Done when `done` or when it has items and every item's
     computed state is Done;
   - monotonic: a Ref whose register state is Done stays Done;
   - summary: `<ID> <item>` (backticks removed) or `#N <title>`, at most 255 characters (`…`).
6. **Register** (`Register`): key `ai-factory.<owner>.<repo>` (part 1: `schema`, `repository`,
   `label`, `parts`, `tickets`, `alarms`) and `ai-factory.<owner>.<repo>.<n>` for further parts
   (`tickets`, `alarms`); `tickets[Ref] = {"k": key, "s": state, "r"/"q": the resolution of a Done
   and where it came from, "h": summary fingerprint (8 hex of sha256), "v": tag or null, "l":
   remote link written}`; tickets in Ref order, then alarms (each message cut at 1000
   characters), fill the parts, each measured as JSON to at most 30000 bytes (review R1-2, R2-1,
   R2-3). Written at the end of the run (also after an error, in a `finally`) when changed, never
   in a dry-run.
7. **Ticket property `ai-factory`**: `{"schema": 1, "repository", "ref", "corrections": [ISO
   times], "label_comment": bool}`; written in the creating call, updated (`set_issue_property`)
   after a correction or the label comment.
8. **Projection run** (`project(jira, github, git, target, mode, now)`):
   1. read the GitHub side and git; compute; read the register (`myself` → accountId);
   2. label search (paged by `nextPageToken`, fields `summary,status,labels,resolution,fixVersions`,
      property `ai-factory`): a ticket whose property names another repository → alarm, never
      written; without a property → counted as an intake candidate; ours and not in the register
      → added (state = its current status, link flag false) – the recovery after an interruption;
   3. a configured label different from the register's → every registered ticket gets the new
      label and loses the old one (no comment); the register records the new label only after a
      run in which no label edit was refused, so an interrupted relabel resumes (review R1-3,
      R2-2, R2-6);
   4. for each Ref without a ticket: create (type, summary, labels, description in ADF naming the
      Ref, property), then the remote link (`globalId` `ai-factory:<Ref>`), then step 5;
   5. for each registered Ref – in `full` all, in `project` those whose computed state, summary
      fingerprint or version differs from the register or whose link flag is false – take the
      ticket from the search (or `get_issue` when the label is gone; 404 → alarm "deleted", kept in
      the register, never re-created) and apply: label (restore, comment once), summary, state,
      fixVersion, remote link;
   6. alarms: those found now, plus in `project` the register's open alarms of tickets not
      examined (fuse until a date, foreign or deleted tickets), so the latest run lists every open
      alarm; the register keeps the current list.
9. **State move** (`move(ticket, target, resolution)`): at most 12 steps; each step reads the
   transitions; a transition to the target is taken (with `fields.resolution` when the target is
   Done and the transition offers it); otherwise the transition to the not yet visited status
   nearest to the target in the order of the 10 states; none → alarm "no path from X to Y". A
   resolution other than Done that no transition took → a comment naming it and GitHub's
   `state_reason`. Leaving Done: after the move `get_issue`; a resolution left → alarm.
10. **Corrections and the fuse**: a ticket whose status differs from the computed one is a
    correction when its status also differs from the register's state (a person or a rule moved
    it); with two corrections in the last 7 days (`corrections` of the property) it is left and an
    alarm "fuse: corrections stopped until <date>" is raised; otherwise moved, the time recorded,
    and on the first correction of the window a comment. A move after a repository change (status
    equal to the register's state) is not a correction.
11. **Report**: `Report` gains `actions` (created, moved, corrected, labelled, renamed, versioned,
    linked), `alarms` and `warnings`; text, JSON (`schema: 1`, `status: ok | alarms`) and Markdown;
    `--report FILE` writes the JSON (the workflow uploads it); in a workflow each alarm is also
    printed as `::error title=tracker-sync::…`; exit 1 with an alarm. A dry-run sends no write and
    lists the planned writes; for a ticket it would create, the state it would set.
12. **Command line**: `--mode project|full` now run the projection; `main(..., github_url=…,
    now=…)` for the tests; `GITHUB_TOKEN` required for these modes only.

### `scripts/tests/fake_jira.py` (extended)

A ticket store (`issues`: key, id, type, summary, labels, description, status, resolution,
fixVersions, properties, comments, remote links by `globalId`), `versions`, `user_properties` per
account, and a workflow: `transitions` maps a status to the statuses it may go to (default: every
state to every other, as a simplified company-managed workflow), `resolution_field` (transitions to
Done offer `resolution`), `clears_resolution` (leaving Done clears it). The search filters by the
label in the JQL and pages with `nextPageToken`. `break_at_write = n` answers 503 from the n-th
write on (an interrupted run). Helpers for the tests: `move(key, status)` (a person's move),
`ticket(ref)`. Every new operation is validated against the extract as before.

### `scripts/tests/fake_github.py` (new, core only)

Serves `GET /repos/{o}/{r}/issues` and `/pulls` from lists, with `per_page` paging and `Link`
headers, a Bearer token check, and records the requests.

### `scripts/tests/repo_builder.py` (new, core only)

Builds a temporary git repository: `develop` and `main`, a roadmap file, a "squash merge" of a
pull request (a commit on `develop` or `main`, returning its sha), a release (merge `develop` into
`main` and tag `v*`), a revert, branches.

### Pin

`OPERATIONS` gains the operations above; `python3 scripts/jira_openapi_pin.py --from <file>`
rebuilds `scripts/tests/fixtures/jira/swagger-v3.extract.json` (same sha256, the fetch date
kept); the contract test's list follows `OPERATIONS`.

### `stacks/common/managed/tracker-sync.yml`

Job `jira`: `permissions: {contents: read, issues: read, pull-requests: read}`; checkout with
`fetch-depth: 0`; `GITHUB_TOKEN: ${{ github.token }}`; the bot with `--report
tracker-sync-report.json`; then `actions/upload-artifact` (pinned like `ci.yml`, v7.0.2) with
`if: always()`, `name: tracker-sync-report`, `if-no-files-found: ignore`. The profile job and CI's
"no Jira" guard are unchanged.

### Docs

- `docs/tech.md` "Bot `tracker-sync`": the projection – what it reads, the state table, the
  register and the property, `project` vs `full`, alarms and exit codes, the report artifact.
- `docs/architecture.md`: the projection's data flow (GitHub + git → computation → Jira).
- `docs/runbooks/jira-overlay.md`: the first projection (dry-run first, then `full` by dispatch),
  reading alarms, the fuse, a deleted ticket, changing `jira.label`.
- `docs/structure.md`: the new test files.
- `docs/roadmap.md`: US-36 `done` with `#429` (FR-49 stays `accepted`: US-37, US-38, T-50 open).

## Breaking change (ADR-0074)

Not breaking: no product has `external-tracker: jira` yet; the managed workflow's Jira job, which
runs only with the overlay on, gains read permissions, the full history and an artifact; a product
without the overlay sees no change in behaviour.

## Tests

- `scripts/tests/test_tracker_sync_projection.py` (new): row parsing (and equality with
  `check_roadmap.py` on `docs/roadmap.md`), the closing pattern equal to `check_roadmap.CLOSING`,
  the state table for every row state and issue outcome, Epic rule, monotonic Done; first run
  creates one ticket per Ref with label, property, remote link and state; a second run writes
  nothing (SC-004); interruption after each write in turn then a full run → one ticket per Ref
  (SC-002); summary update, description untouched; dry-run (no write, planned list); the ADR-0081
  scenarios (ordinary work through Ready for Deployment to Done with fixVersion `v`/no-`v`/none, a
  hotfix, several pull requests, a revert, a `dropped` row, `not_planned`, `duplicate`, a manual
  Done corrected, a correction loop with the fuse and its reset after 7 days, no path, a resolution
  left after leaving Done); label restore with one comment, label change, foreign ticket, intake
  candidates; deleted ticket alarm; register split over parts; alarms carried by `project`; exit
  codes and `::error` lines; GitHub token missing → 2; incomplete history → 2;
  `fake.violations == []` after every test.
- `scripts/tests/test_tracker_sync.py`: the US-35 stub tests of `project`/`full` replaced (they
  now need GitHub); bootstrap unchanged.
- `scripts/tests/test_tracker_sync_contract.py`: covers the new operations (each called once).
- `scripts/tests/test_tracker_sync_workflow.py`: the Jira job's permissions, `fetch-depth: 0`,
  `GITHUB_TOKEN`, `--report`, the upload step with `if: always()`.

## Project Structure

```text
scripts/tracker_sync.py                         # the bot (managed): projection added
scripts/tests/fake_jira.py                      # ticket store, workflow, properties, versions
scripts/tests/fake_github.py                    # new
scripts/tests/repo_builder.py                   # new
scripts/tests/fixtures/jira/swagger-v3.extract.json   # +10 operations
scripts/tests/test_tracker_sync_projection.py   # new
scripts/tests/test_tracker_sync.py, test_tracker_sync_contract.py, test_tracker_sync_workflow.py
stacks/common/managed/tracker-sync.yml
docs/tech.md, docs/architecture.md, docs/structure.md, docs/runbooks/jira-overlay.md, docs/roadmap.md
```

## Complexity Tracking

None: no principle is violated.
