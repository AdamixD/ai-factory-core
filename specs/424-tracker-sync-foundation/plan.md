# Implementation Plan: `tracker-sync` foundation

**Branch**: `feat/424-tracker-sync-foundation` | **Date**: 2026-12-09 | **Spec**: [spec.md](spec.md)

## Summary

A standard-library script `scripts/tracker_sync.py` (managed into every product) reads
`external-tracker` and `jira:` from the profile, does nothing without `external-tracker: jira`,
and otherwise talks to Jira only through the gateway `api.atlassian.com/ex/jira/<cloudId>` with
the platform account's token. This item gives it the modes `project` and `full` as stubs (US-36
fills them), mode `bootstrap` with every check of the Clarifications, a dry-run, a text, JSON and
job-summary report and bounded retries. A fake Jira (`scripts/tests/fake_jira.py`) serves the
operations from a pinned extract of the Jira Cloud REST OpenAPI and refuses anything the extract
does not define; it also checks its own responses against the extract, so every test is a contract
test. A managed workflow `tracker-sync.yml` runs the bot after pushes to `develop` and `main`, on
the working-hours schedule and on dispatch, in one `concurrency` group, with the Environment `jira`
only where the overlay is on. One runbook covers the setup.

## Technical Context

**Language/Version**: Python 3.11+ standard library (`urllib.request`, `json`, `argparse`,
`http.server` for the fake); GitHub Actions YAML

**Primary Dependencies**: none at run time (FR-001); the generator test that compares the profile
rules runs under the generator's existing `uv` environment (PyYAML)

**Storage**: none; the bot writes nothing to the repository; the report goes to stdout and
`$GITHUB_STEP_SUMMARY`

**Testing**: `python3 -m unittest discover -s scripts/tests` (bot, fake, contract, workflow);
`generator/tests` (profile rules mirror); the init smoke in `.github/workflows/ci.yml`

**Target Platform**: GitHub-hosted `ubuntu-latest` runners; a maintainer's shell for a local
`bootstrap`

**Project Type**: CLI script + managed workflow

**Performance Goals**: `bootstrap` makes about ten requests; a run ends in under a minute against
a healthy Jira

**Constraints**: no LLM, no commit, no Jira call without `external-tracker: jira`, no secret in
output (GR-SEC-001, GR-SEC-004), ordinary project permissions only (ADR-0078)

**Scale/Scope**: one Jira project per repository; tens of issue types and statuses at most

## Constitution Check

| Principle | Result |
|---|---|
| I. Spec Kit path | Pass – full path (`scripts/`, `stacks/common/`, `.github/workflows/ci.yml`) |
| II. `docs/` living state | Pass – `docs/tech.md`, `docs/architecture.md`, `docs/structure.md` and the runbook in the same pull request; the roadmap row US-35 set `done` in its own commit |
| III. Stable IDs | Pass – no new ID; cites FR-49, ADR-0078, ADR-0079, ADR-0081, ADR-0074 |
| IV. No fork of Spec Kit | Pass – nothing under `.specify/` changes |
| V. One source, two agents | Pass – no skill, agent or generated file changes |
| VI. Guardrails are checks | Pass – no `MUST` rule changes; ADR-0078's "no Jira from CI and the merge train" becomes a test (FR-016) |
| VII. Decisions recorded | Pass – ADR-0078, ADR-0079, ADR-0081 (accepted) and the spec's Clarifications; nothing new is architecturally significant |
| VIII. English | Pass |

## Design

### Decisions from research

- **Gateway and cloudId** (Atlassian, "Manage API tokens for service accounts"): a scoped token
  works only through `https://api.atlassian.com/ex/jira/<cloudId>`, with Bearer or Basic; the
  cloudId is the `cloudId` of `GET https://<site>/_edge/tenant_info` (no authentication).
- **Classic scopes** suffice: every operation the bot uses (this item and US-36/37) lists
  `read:jira-work`, `write:jira-work` or `read:jira-user` as its current classic scope in the
  OpenAPI's `x-atlassian-oauth2-scopes`.
- **Resolutions** are read with `GET /rest/api/3/resolution/search` (paged): `GET /resolution` is
  deprecated in the pinned file, and the contract test refuses deprecated operations.
- **`mypermissions`** requires the `permissions` query parameter (the file's `x-changes`).
- **Statuses per issue type**: `GET /project/{key}/statuses` (`IssueTypeWithStatus`); hierarchy
  levels and the subtask flag: `GET /issue/createmeta/{key}/issuetypes` (paged,
  `IssueTypeIssueCreateMetadata.hierarchyLevel`). Workflows and transitions cannot be read
  without an administrator, so `bootstrap` checks states only (spec Assumptions).
- The upstream file is 2.5 MB and its `info.version` is a snapshot hash, so the pin is its sha256;
  the extract of the operations below and their schemas is about 80 KB. Many of its schemas set
  `additionalProperties: false`, so validating the fake's responses is a real check.

### `scripts/tracker_sync.py` (new, managed)

Module constants:

- `GATEWAY = "https://api.atlassian.com"`; `STATES` – the 10 states of ADR-0081 in order;
  `BOT_TYPES = {"Epic": 1, "Story": 0, "Task": 0, "Bug": 0}` (name → required hierarchy level);
  `INTAKE_TYPE = "Initiative"`; `PERMISSIONS` (the 7 required); `ADMIN_PERMISSIONS =
  ("ADMINISTER", "ADMINISTER_PROJECTS")`; `RESOLUTIONS = ("Done", "Won't Do", "Duplicate")`;
  `LINK = "relates to"`; `SCOPES = ("read:jira-work", "write:jira-work", "read:jira-user")`.
- `OPERATIONS`: name → `(method, path template, kind)` with kind `read` or `write`, the one list
  the client, the fake, the pin and the contract test share:
  `myself` GET `/rest/api/3/myself`; `project` GET `/rest/api/3/project/{projectIdOrKey}`;
  `statuses` GET `/rest/api/3/project/{projectIdOrKey}/statuses`; `createmeta` GET
  `/rest/api/3/issue/createmeta/{projectIdOrKey}/issuetypes`; `mypermissions` GET
  `/rest/api/3/mypermissions`; `resolutions` GET `/rest/api/3/resolution/search`; `linktypes` GET
  `/rest/api/3/issueLinkType`; `search` POST `/rest/api/3/search/jql` (read); `create_issue` POST
  `/rest/api/3/issue` (write; the write probe now, the projection's create in US-36).
- The profile rules of US-34, mirrored (`TRACKERS`, `JIRA_KEYS`, `TECHNICAL_LABELS`,
  `LABEL_MAX`, the label, site and project patterns); a generator test keeps them equal to
  `generator/factory/profile.py`.

Profile reading (`read_target(root) -> Target | None`): a line reader for the two top-level keys
(`external-tracker: <value>`, `jira:` with 2-space indented `site`, `project`, `label`; quotes
and trailing comments stripped, as `scripts/data_model.py` reads its block). No file → usage
error. `external-tracker` absent or `none` → `None` (a `jira:` block then is an error, as in
US-34). Any other value, a missing or unknown key, or a value breaking its rule → `ConfigError`
naming the key. `Target(site, project, label)`.

HTTP (`class Jira`):

- `__init__(site_url, gateway, token, user, dry_run, sleep=time.sleep, timeout=30)`.
- `cloud_id()`: `GET <site_url>/_edge/tenant_info`; no `cloudId` or an HTTP error →
  `TrackerError("cannot read the cloudId of <site>")`.
- `call(name, path_params, query=None, body=None, probe=False) -> Response(status, json)`:
  builds `<gateway>/ex/jira/<cloudId><path>`; header `Authorization: Bearer <token>`, or
  `Basic base64(user:token)` when `JIRA_USER` is set; `Accept` and `Content-Type` JSON. A `write`
  operation in a dry-run is not sent: it is appended to `planned` (method, path, body) and returns
  `None`. Non-2xx answers are returned, not raised, so checks can read 400/401/404. 429 and 5xx (and
  `URLError`) are retried at most 3 times with `Retry-After` (capped at 60 s) or 2, 4, 8 s, then
  `TrackerError`. The token never enters a message; error texts show the method, the path
  template and the status.
- `confluence_probe()`: `GET <gateway>/ex/confluence/<cloudId>/wiki/rest/api/space?limit=1`.

`bootstrap(jira, target) -> Report`, in order; a stopping gap ends the checks:

1. **Token** – `myself`: 401 → gap "the token is not accepted (or lacks read:jira-user)", stop;
   facts: account id, account type, display name.
2. **Project** – `project`: 404 → gap "project <key> not found or not visible to the account",
   stop; facts: key, name, style (`classic` = company-managed, reported only).
3. **States** – `statuses`: for each of `BOT_TYPES` missing from the answer → gap; for each present,
   every state of `STATES` missing (names compared case-folded) → one gap naming the type and the
   states; Initiative missing or lacking states → warning (Task is the fallback intake type).
4. **Hierarchy** – `createmeta`, every page (`startAt` + `maxResults` until `total`): a bot type
   that is missing, is a subtask or has another level → gap; Initiative's level → fact.
5. **Permissions** – `mypermissions?projectKey=<key>&permissions=<7 + 2 admin>`: each required one
   without `havePermission` → gap; each admin one held → warning "the bot needs only ordinary
   project permissions (ADR-0078)".
6. **Resolutions** – `resolutions`, every page: each of `RESOLUTIONS` missing (case-folded) → gap.
7. **Link type** – `linktypes`: none with inward and outward equal to "relates to" (case-folded)
   → gap; fact: its name.
8. **Label** – `search` with `jql: project = "<key>" AND labels = "<label>"`, `maxResults: 1`,
   `fields: ["key"]`: a read probe of the search the bot uses; fact: whether tickets carry the label.
9. **Scope** – `read:jira-user` and `read:jira-work` are proven by steps 1–8 (a 401 there is a gap
   naming the scope); `write:jira-work` by the write probe `create_issue` with
   `{"fields": {}}`: 400 or 404 → present; 401 → gap "the token lacks write:jira-work"; 403 → gap
   "the account may not create issues"; 2xx → gap "the write probe was accepted – check the
   project for an empty issue" (never expected); in a dry-run → "not checked". The Confluence
   probe: 2xx → gap "the token is not Jira-only (it reaches Confluence)"; anything else → fact.

`Report`: `checks` (id, facts, gaps, warnings), `not_checked`, `planned` writes (dry-run),
`status` (`ok` | `gaps`). Renderers: text (stdout), Markdown (appended to `$GITHUB_STEP_SUMMARY`
when set), JSON (`--json`, `schema: 1`).

CLI (`main(argv, env, *, site_url=None, gateway=GATEWAY, sleep=time.sleep) -> int`; tests pass
the fake's URL, production code has no URL override):

```text
tracker_sync.py --mode {project,full,bootstrap} [--dry-run] [--root DIR] [--json]
tracker_sync.py --print-tracker [--root DIR]      # prints none | jira (the workflow's profile job)
```

- Overlay off → message "external-tracker is none: the overlay is off, no call to Jira", 0.
- `project`, `full` → `JIRA_TOKEN` must be set (configuration error otherwise), then the notice
  "mode <m>: the projection arrives with US-36; nothing to do", 0, no request.
- A run that calls nothing prints its notice as text, or as JSON with `--json`, and appends it to
  the job summary (FR-010; review R1-3).
- `bootstrap` → 0 ok, 1 gaps.
- `ConfigError`, `TrackerError`, usage → message on stderr, 2.

### `scripts/tests/fake_jira.py` (new, core only)

- `FakeJira` – a `ThreadingHTTPServer` on `127.0.0.1:0` in a thread; `url`; context manager.
- `project` – the trial shape, a plain dict a test may change: cloudId, key `FIN`, style
  `classic`, issue types Epic (1), Story, Task, Bug (0), Subtask (-1, subtask), Initiative (0),
  each with the 10 states; the account (`accountType: app`) and its permissions (the 7, no admin);
  resolutions Done, Won't Do, Duplicate (paged by 2 to test paging); link types Blocks, Cloners,
  Duplicate, Relates; token scopes `SCOPES`; `confluence: False`; labelled issues `[]`;
  `createmeta_page_size: 2`.
- Authentication: Bearer `<token>` or Basic `<user>:<token>` as configured; otherwise 401.
- Routing: `GET /_edge/tenant_info`; `GET /ex/confluence/<cloudId>/...` (401 unless
  `confluence`); `/ex/jira/<cloudId>/rest/api/3/...` matched against the pin. A request whose
  method and path match no pinned operation, whose query names an undefined parameter or lacks a
  required one, or whose body fails the request schema → recorded in `violations` and answered
  400. A token without the operation's classic scope → 401 `Unauthorized; scope does not match`.
- Handlers per operation answer from `project`; `create_issue` answers 400 (`ErrorCollection`) to
  a body without `project` and 201 otherwise (counted, never expected from the bot here).
- Every answer of a pinned operation is validated against its pinned response schema for that
  status; a mismatch → `violations` (so the fake cannot drift from Jira).
- `requests` (method, path, operation, kind) and `writes()`; `fail_next` – a queue of
  `(status, headers)` to inject 429/5xx.

### `scripts/tests/openapi_check.py` (new, core only)

A minimal validator of the subset the extract uses: `$ref` (local), `type` (with `nullable`),
`properties`, `required`, `additionalProperties` (bool or schema), `items`, `enum`, `allOf`,
`oneOf`, `anyOf`, `maxLength`, `uniqueItems`; `format`, `readOnly`, `writeOnly` and descriptions
ignored. Returns a list of error paths. `match(pin, method, path)` → operation and path params.

### Pin: `scripts/tests/fixtures/jira/swagger-v3.extract.json` and `scripts/jira_openapi_pin.py`

- The extract is an OpenAPI document: `openapi`, `info`, `paths` (only the operations of
  `OPERATIONS`, whole), `components.schemas` (only the schemas they reference, transitively) and
  `x-pin`: `source` (the URL), `sha256` (of the full upstream file), `fetched` (date),
  `operations` (the names).
- `scripts/jira_openapi_pin.py [--from FILE] [--check]` (core only): reads the upstream file (from
  the URL, or a downloaded file), prints its sha256, writes the extract from
  `tracker_sync.OPERATIONS`; `--check` rebuilds it from the given file and fails when it differs
  (used after a refresh, not in CI – CI never downloads it).

### `stacks/common/managed/tracker-sync.yml` (new, managed to `.github/workflows/tracker-sync.yml`)

- `on`: `push` (branches `develop`, `main`), `schedule` (`17 6-16 * * 1-5`), `workflow_dispatch`
  (inputs `mode`: choice `full | project | bootstrap`, default `bootstrap`; `dry-run`: boolean,
  default `false`).
- `permissions: contents: read`; `concurrency: {group: tracker-sync, cancel-in-progress: false}`.
- Job `profile` (no Environment, no secret): checkout (`persist-credentials: false`), then
  `tracker="$(python3 scripts/tracker_sync.py --print-tracker)"` into `$GITHUB_OUTPUT`; an invalid
  profile fails this job.
- Job `jira` (`needs: profile`, `if: needs.profile.outputs.tracker == 'jira'`, `environment:
  jira`, `timeout-minutes: 30`): checkout (`persist-credentials: false`), then the bot with
  `JIRA_TOKEN: ${{ secrets.JIRA_TOKEN }}`, `JIRA_USER: ${{ vars.JIRA_USER }}` and the mode from
  the event (push → `project`, schedule → `full`, dispatch → the input), passed through `env:`
  and never interpolated into the script; `--dry-run` when the input is true.
- `stacks/common/stack.yaml` `managed:` gets the workflow and `scripts/tracker_sync.py`.
- Core gets no `.github/workflows/tracker-sync.yml` (core's profile has no tracker).

### CI and the "no Jira" guard

- `.github/workflows/ci.yml`, init smoke: the product has `.github/workflows/tracker-sync.yml` and
  `scripts/tracker_sync.py`, and `python3 scripts/tracker_sync.py --mode full` in it prints that
  the overlay is off and exits 0.
- `scripts/tests/test_tracker_sync_workflow.py` (FR-016): no file of core's
  `.github/workflows/`, `stacks/*/managed/*.yml` (except `tracker-sync.yml`), `scripts/ci/`,
  `scripts/merge-pr.sh`, `scripts/update-pr-branch.sh`, `scripts/squash_body.py` or
  `scripts/merge_registers.py` contains `atlassian`, `JIRA_TOKEN`, `environment: jira` or runs
  `tracker_sync.py` (an existence check `test -f …/tracker_sync.py` and the smoke run with the
  overlay off are allowed by an explicit pattern).

### Docs

- `docs/runbooks/jira-overlay.md` (new): roles (organisation administrator: the service account
  and its scoped token with the 3 scopes; project administrator: the account in the project with
  an ordinary role; maintainer: the profile keys, the Environment), the `gh api` commands
  (`PUT repos/{owner}/{repo}/environments/jira` with `deployment_branch_policy`
  `custom_branch_policies: true`, two `deployment-branch-policies` for `develop` and `main`,
  `gh secret set JIRA_TOKEN --env jira`, optional `gh variable set JIRA_USER --env jira`), the
  local `bootstrap` (`JIRA_TOKEN=… python3 scripts/tracker_sync.py --mode bootstrap --root <dir>`,
  a scratch directory with a profile for the trial before any product), the dispatch, reading the
  report, a dispatch from another branch refused by the Environment.
- `docs/tech.md`: a section "Bot `tracker-sync`" (FR-49, ADR-0078): files, modes, exit codes,
  authentication, the pin and its refresh, the fake; the "External tracker" bullet links to it.
- `docs/architecture.md`: the bot beside CI and the merge train (one writer, separate workflow).
- `docs/structure.md`: the new files.
- `docs/roadmap.md`: US-35 `ready`→`done` with `#424` (its own commit at the end, af-pr step 4).
  FR-49 stays `accepted` (US-36, T-50 open).

## Breaking change (ADR-0074)

Not breaking: two new managed files; a product without `external-tracker: jira` runs only the
profile job and calls nothing; no existing file's behaviour changes. The pull request description
says `Not breaking: …` if `check_breaking.py` flags the new managed files.

## Tests

- `scripts/tests/test_tracker_sync.py`: profile reading (absent, `none`, `jira`, each invalid key
  → `ConfigError` naming it, no file → usage error); overlay off → 0 and zero requests in every
  mode; `project`/`full` stubs (0, zero requests; no token → 2); `bootstrap` on the trial shape →
  0, no gap, the Initiative level reported; one test per gap of User Story 1 (each a single named
  gap, exit 1); warnings (Initiative without states, admin permission); token rejected → stop;
  project missing → stop; scope (no write scope → 401 gap; Confluence reachable → gap); dry-run
  → zero writes, scope "not checked"; Basic with `JIRA_USER`; retry on 429 with `Retry-After` and
  on 503, then exit 2 after the limit; tenant info failure → 2; paging of createmeta and
  resolutions; JSON and Markdown output; the token never in stdout, stderr or the summary;
  `fake.violations == []` after every test.
- `scripts/tests/test_tracker_sync_contract.py`: the extract's `x-pin` (URL, 64-hex sha256,
  date, names equal to `OPERATIONS`), its paths equal `OPERATIONS` and none is deprecated, every
  `$ref` resolves; each pinned operation called once against the fake with a valid request → a
  pinned status and no violation; the fake refuses an unpinned path, an undefined query parameter,
  a missing required one and an invalid body; validator unit cases.
- `scripts/tests/test_jira_openapi_pin.py` (review R1-1): the refresh rebuilds the committed extract
  from a synthetic newer upstream, drops unused operations and schemas, keeps path-level parameters,
  fails on an operation missing upstream; `--check` equal → 0, different → 1.
- `scripts/tests/test_tracker_sync_workflow.py`: triggers, cron, dispatch inputs, permissions,
  concurrency, the profile job without secrets or Environment, the Jira job's `if`, Environment,
  env and mode mapping; the `managed:` entries; FR-016.
- `generator/tests/test_tracker_sync_profile.py`: the mirrored constants equal those of
  `generator/factory/profile.py`, and both readers agree on a table of profiles.
- CI init smoke (above); `uv run generator/factory_sync.py --check`.

## Project Structure

```text
scripts/tracker_sync.py                         # the bot (managed into products)
scripts/jira_openapi_pin.py                     # refresh of the pin (core only)
scripts/tests/fake_jira.py                      # fake Jira (core only)
scripts/tests/openapi_check.py                  # minimal OpenAPI schema validator (core only)
scripts/tests/fixtures/jira/swagger-v3.extract.json
scripts/tests/test_tracker_sync.py
scripts/tests/test_tracker_sync_contract.py
scripts/tests/test_tracker_sync_workflow.py
generator/tests/test_tracker_sync_profile.py
stacks/common/managed/tracker-sync.yml          # -> .github/workflows/tracker-sync.yml
stacks/common/stack.yaml                        # managed: +2
.github/workflows/ci.yml                        # init smoke
docs/runbooks/jira-overlay.md, docs/tech.md, docs/architecture.md, docs/structure.md, docs/roadmap.md
```

## Complexity Tracking

None: no principle is violated.
