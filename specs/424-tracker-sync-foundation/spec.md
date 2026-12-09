# Feature Specification: `tracker-sync` foundation (#424)

**Feature Branch**: `feat/424-tracker-sync-foundation`

**Created**: 2026-12-09

**Status**: Draft

**Input**: User Story #424, roadmap item US-35 of epic E8 (#414): the bot `tracker-sync` exists as
a deterministic, standard-library script without an LLM that never commits, with a dry-run and
mode `bootstrap`, tested against a fake Jira and a contract test against the pinned Jira Cloud
REST OpenAPI, and runs in one managed workflow with one `concurrency` group, the GitHub
Environment `jira` and a schedule in working hours (FR-49, ADR-0078). It reads the profile keys
of US-34 (#421). The projection (modes `project` and `full`, US-36) and the intake gate (US-37)
build on it.

## Clarifications

### Session 2026-12-09 (feature grilling, `af-grilling`; the maintainer accepted every recommendation)

- Q: How does the bot authenticate? → A: only through the gateway
  `https://api.atlassian.com/ex/jira/<cloudId>`; the cloudId comes from
  `https://<site>/_edge/tenant_info`. By default Bearer with `JIRA_TOKEN` alone; when the
  Environment variable `JIRA_USER` is set, Basic `JIRA_USER:JIRA_TOKEN`. A personal fallback
  token must be a scoped token too.
- Q: How does `bootstrap` check the token's scope? → A: the classic scopes `read:jira-work`,
  `write:jira-work` and `read:jira-user`. Every read operation the bot uses is probed; the write
  scope is probed with deliberately invalid requests (a 400 or 404 answer means the scope is
  there, a 401 is a gap) that create nothing; a Confluence probe through the gateway must be
  refused, otherwise the gap "the token is not Jira-only". In a dry-run the write probes are
  skipped and reported as "not checked".
- Q: What is a gap? → A: one of the 10 states of ADR-0081 (exact names, case ignored) missing for
  Epic, Story, Task or Bug is a gap, for Initiative a warning (Task is the fallback intake type).
  Hierarchy: Epic at level 1 and Story, Task and Bug at level 0, otherwise a gap; Initiative's level
  is only reported. A missing permission of `BROWSE_PROJECTS`, `CREATE_ISSUES`, `EDIT_ISSUES`,
  `TRANSITION_ISSUES`, `RESOLVE_ISSUES`, `LINK_ISSUES`, `ADD_COMMENTS` is a gap; holding
  `ADMINISTER` or `ADMINISTER_PROJECTS` is a warning. A missing resolution Done, Won't Do or
  Duplicate, or no link type whose outward and inward descriptions are "relates to", is a gap.
- Q: How is the Jira REST OpenAPI pinned? → A: an extract of the operations the bot uses and the
  schemas they reference, committed with a pin (the source URL, the sha256 of the full upstream
  file, the date) and a refresh script. The fake Jira checks every request against the pin
  (method, path, body), so every test is also a contract test; a separate test checks the fake's
  responses against the response schemas; a small standard-library validator.
- Q: What do modes `project` and `full` do in this item? → A: the workflow is wired in full (a
  push to `develop` or `main` → `project`, the schedule → `full`, a dispatch → the chosen mode and
  dry-run); in this item `project` and `full` only check the configuration and end successfully
  with a notice that the projection arrives with US-36, without a call to Jira.
- Q: The schedule? → A: `17 6-16 * * 1-5` (UTC): hourly from Monday to Friday, about 07:00–18:00
  Polish time.
- Q: How does the bot reach products? → A: the workflow and the script are managed files of every
  product; a first job reads the profile, and the job with the Environment `jira` runs only with
  `external-tracker: jira` (GitHub creates an Environment that a running job references). Core
  gets no copy of the workflow.
- Q: How does a local `bootstrap` name its target? → A: by the profile only: an option naming the
  repository root (a repository or a directory with `.factory/factory.yaml`), the token from the
  environment; no options for site, project or label.
- Q: The runbook? → A: one runbook in core: the `gh api` commands that create the Environment
  `jira` with the deployment branches `develop` and `main` and the secret `JIRA_TOKEN`, the service
  account and its token's scopes, and the local `bootstrap`. Products link to it; the product
  template does not change in this item.

## User Scenarios & Testing *(mandatory)*

### User Story 1 - The maintainer checks a Jira project before the overlay writes to it (Priority: P1)

The maintainer of a repository with `external-tracker: jira` runs `bootstrap` (locally with the
platform account's token, or by dispatching the workflow) against the configured Jira project.
The bot reads the project's states per issue type, the issue types' hierarchy levels, the
account's permissions, the resolutions, the link types and the token's scope, and either reports
that the project is ready or stops with the list of gaps, each naming what is missing and where.

**Why this priority**: ADR-0078 makes `bootstrap` the gate before any write to Jira; the trial
project (T-50) starts with it, and a project with gaps would make the projection fail ticket by
ticket.

**Independent Test**: run `bootstrap` against a fake Jira shaped like the trial project (a
company-managed project with the 10 states, the types Epic, Story, Task, Bug, Subtask and
Initiative, the default resolutions, the link type "Relates", an ordinary member's permissions
and a Jira-only token); it reports no gap. Remove one element at a time; each run stops with
exactly that gap.

**Acceptance Scenarios**:

1. **Given** a profile with `external-tracker: jira` and a Jira project shaped like the trial
   project, **When** `bootstrap` runs, **Then** it reports the states per issue type, the
   hierarchy levels, the permissions, the resolutions, the link type and the token's scope, lists
   no gap and ends successfully.
2. **Given** the state "Ready for Deployment" is missing for Story, **When** `bootstrap` runs,
   **Then** it ends with the gaps status and the gap names the issue type Story and the state.
3. **Given** Initiative lacks the states, **When** `bootstrap` runs, **Then** it reports a warning
   (Task is the fallback intake type) and no gap for it.
4. **Given** the account lacks `TRANSITION_ISSUES`, or the resolution Won't Do is missing, or no
   link type relates both ways, or Epic is not at hierarchy level 1, **When** `bootstrap` runs,
   **Then** each is a named gap.
5. **Given** the account holds `ADMINISTER_PROJECTS`, **When** `bootstrap` runs, **Then** it
   warns that the bot needs only ordinary permissions, and this alone is not a gap.
6. **Given** a token without the write scope, **When** `bootstrap` runs, **Then** the write probe
   is answered 401 and the gap names the missing scope; nothing is created in Jira.
7. **Given** a token that also reaches Confluence, **When** `bootstrap` runs, **Then** the gap
   says the token is not Jira-only.
8. **Given** the project key does not exist or the account cannot browse it, **When** `bootstrap`
   runs, **Then** it stops with that gap and makes no further project checks.

---

### User Story 2 - A dry-run shows what the bot would write without writing (Priority: P1)

Whoever runs the bot can add a dry-run: the bot reads from Jira as usual and, instead of sending
any write, reports each write it would make.

**Why this priority**: ADR-0078 requires a dry-run; the projection (US-36) is first tried on a
real project in a dry-run, and `bootstrap`'s write probes must be avoidable.

**Independent Test**: run `bootstrap` with the dry-run against the fake Jira; the fake records no
write request, and the report marks the write scope "not checked".

**Acceptance Scenarios**:

1. **Given** a dry-run, **When** the bot would send a write, **Then** no write request reaches
   Jira and the report lists the write it would have made.
2. **Given** a dry-run `bootstrap`, **When** it runs, **Then** every read check runs, the write
   probes are skipped and reported as "not checked", and no write request reaches Jira.

---

### User Story 3 - The bot runs in one managed workflow and only where Jira is on (Priority: P1)

Every product receives one workflow for the bot. It runs after a push to `develop` or `main`, on
a schedule in working hours and when dispatched (with a mode and a dry-run). One `concurrency`
group serialises its runs. Only in a repository with `external-tracker: jira` does a job run with
the GitHub Environment `jira`, which gives the secret `JIRA_TOKEN` to `develop` and `main` only.

**Why this priority**: ADR-0078 puts the only writer to Jira in one workflow with one
`concurrency` group; a product without Jira must pay nothing and must not get an Environment it
never asked for.

**Independent Test**: read the managed workflow: its triggers, its `concurrency` group, its
first job reading the profile and its Jira job's condition and Environment; render a product with
`factory init` and find the workflow and the script there.

**Acceptance Scenarios**:

1. **Given** a product without `external-tracker` or with `none`, **When** the workflow runs,
   **Then** the profile job reports that the overlay is off and the Jira job is skipped, so the
   Environment `jira` is never referenced by a running job and no call to Jira is made.
2. **Given** a product with `external-tracker: jira`, **When** a push to `develop` or `main`
   happens, **Then** the Jira job runs mode `project` with the Environment `jira`; **When** the
   schedule fires, **Then** it runs mode `full`; **When** the workflow is dispatched, **Then** it
   runs the chosen mode, with a dry-run when asked.
3. **Given** two runs start close together, **When** the second starts, **Then** it waits for the
   first (one `concurrency` group for the repository, no run cancelled midway).
4. **Given** this item, **When** modes `project` or `full` run, **Then** they check the
   configuration and end successfully with a notice that the projection arrives with US-36,
   without a call to Jira.
5. **Given** a new product made by `factory init`, **When** it is listed, **Then** it has the
   workflow and the script as managed files, refreshed by every product sync.

---

### User Story 4 - The bot speaks the real Jira API (Priority: P2)

A maintainer of core who changes the bot learns from the tests, without a Jira site, whether every
request the bot makes is one the Jira Cloud REST API defines, and whether the fake Jira answers
as Jira would.

**Why this priority**: ADR-0078's contract test keeps the fake honest; without it, a test suite
green against the fake proves nothing about Jira.

**Independent Test**: the tests run against the fake Jira; a request with a method, path or body
the pinned description does not define fails the test that made it; a fake response that does
not match the pinned response schema fails the contract test.

**Acceptance Scenarios**:

1. **Given** the pinned description, **When** any test makes the bot call the fake Jira, **Then**
   the fake refuses a request whose method and path are not in the pin, or whose body does not
   match the pinned request schema, and the test fails naming it.
2. **Given** each response the fake gives, **When** the contract test runs, **Then** it matches
   the pinned response schema of its operation.
3. **Given** the pin, **When** it is read, **Then** it names the source URL, the sha256 of the
   full upstream file and the date, and the refresh script can rebuild the extract from a newer
   upstream file.

---

### User Story 5 - The maintainer sets up the Environment and the account from one runbook (Priority: P2)

A maintainer turning the overlay on follows one runbook: the service account and its token's
scopes, the Environment `jira` with its deployment branches and secret, the profile keys and the
first `bootstrap`.

**Why this priority**: the setup needs an organisation administrator, a project administrator
and the repository's maintainer; without one runbook the trial (T-50) cannot start.

**Independent Test**: follow the runbook's commands in a scratch repository: the Environment
`jira` exists with the two deployment branches and the secret, and a local `bootstrap` runs.

**Acceptance Scenarios**:

1. **Given** the runbook, **When** a maintainer reads it, **Then** it names who does each step,
   the token's scopes, the `gh api` commands for the Environment, the deployment branches and the
   secret, and how to run `bootstrap` locally and in the workflow.

---

### Edge Cases

- The profile has no `external-tracker`, or `none`: the bot makes no call to Jira in any mode and
  ends successfully, saying the overlay is off (FR-49).
- The profile has `external-tracker: jira` with an invalid `jira:` block (a label without `af-`,
  a site that is not `https://<name>.atlassian.net`): the bot stops with a configuration error
  naming the key and makes no call to Jira.
- `JIRA_TOKEN` is missing or empty in a mode that calls Jira: a configuration error naming the
  variable; the token's value never appears in any output (GR-SEC-004).
- The site's tenant information cannot be read or has no cloudId: the bot stops with an error
  naming the site.
- The token is rejected outright (401 on the first call): `bootstrap` stops with a gap saying the
  token or its user is not accepted, without probing further.
- Jira answers 429 or a 5xx: the bot retries a bounded number of times, honouring `Retry-After`,
  then stops with an error; it never loops.
- The create metadata of the issue types is paged: `bootstrap` reads every page.
- An issue type the bot creates is a subtask type, or is missing from the project: a gap naming
  the type.
- A status name differs only in case from one of the 10 states: it counts as present.
- The workflow is dispatched from another branch: the Environment's deployment branches refuse
  the Jira job; the runbook says so.
- `bootstrap` is run locally against a directory without `.factory/factory.yaml`: a usage error.

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: The bot MUST be one script that uses only the standard library, contains no LLM call,
  never writes to the repository (no commit, no push, no file in the working tree) and is a
  managed file of every product.
- **FR-002**: The bot MUST read `external-tracker` and the `jira:` block (`site`, `project`,
  `label`) from `.factory/factory.yaml` under the repository root it is given (the current
  directory by default) and validate them with the rules of US-34; an invalid value is a
  configuration error naming the key.
- **FR-003**: WHILE `external-tracker` is absent or `none`, the bot MUST make no call to Jira in
  any mode and MUST end successfully with a notice that the overlay is off.
- **FR-004**: The bot MUST offer the modes `project`, `full` and `bootstrap`; in this item
  `project` and `full` MUST check the configuration and end successfully with a notice that the
  projection arrives with US-36, without a call to Jira.
- **FR-005**: The bot MUST call Jira only through the gateway
  `https://api.atlassian.com/ex/jira/<cloudId>`, with the cloudId read from the site's tenant
  information, authenticating with Bearer `JIRA_TOKEN`, or Basic `JIRA_USER:JIRA_TOKEN` when
  `JIRA_USER` is set; it MUST never print the token.
- **FR-006**: The bot MUST offer a dry-run in which no write request reaches Jira and each write
  it would make is reported; reads still happen.
- **FR-007**: `bootstrap` MUST check and report the project's existence and visibility, the states
  per issue type, the issue types' hierarchy levels, the account's project permissions, the
  resolutions, the link types and the token's scope, with the gap and warning rules of the
  Clarifications.
- **FR-008**: `bootstrap` MUST check the token's scope by probing every read operation the bot
  uses, by write probes that Jira must refuse as invalid or not found (never creating anything)
  and by a Confluence probe that must be refused; in a dry-run the write probes are "not checked".
- **FR-009**: `bootstrap` MUST end with the status "ok" when there is no gap and "gaps" when there
  is one, listing every gap; configuration, usage and connection errors MUST have a third,
  distinct status. Statuses: 0 ok, 1 gaps, 2 error.
- **FR-010**: The bot MUST write a text report to its output, MUST add a Markdown report to the
  workflow's job summary when it runs in a workflow, and MUST offer a machine-readable report.
- **FR-011**: The bot MUST retry a 429 or 5xx answer a bounded number of times, honouring
  `Retry-After`, and then stop with an error.
- **FR-012**: A fake Jira for the tests MUST serve the operations the bot uses with the shape of
  the trial project and MUST refuse any request whose method, path or body the pinned
  description does not define.
- **FR-013**: The repository MUST pin an extract of the Jira Cloud REST OpenAPI description (the
  operations the bot uses and the schemas they reference) with its source URL, the sha256 of the
  full upstream file and the date, and a refresh script; a contract test MUST check the fake's
  responses against the pinned response schemas, and every operation the bot calls MUST be in the
  pin.
- **FR-014**: One managed workflow MUST run the bot: on a push to `develop` or `main` (mode
  `project`), on the schedule `17 6-16 * * 1-5` (mode `full`) and on a dispatch (a chosen mode and
  a dry-run), in one `concurrency` group for the repository that never cancels a running run.
- **FR-015**: The workflow's first job MUST read the profile without any secret; the job that
  calls the bot with the Environment `jira` MUST run only when `external-tracker: jira`, with
  read-only repository permissions.
- **FR-016**: A test MUST show that no CI workflow, no merge train script and no other managed
  workflow calls Jira or references `JIRA_TOKEN` (ADR-0078 Confirmation).
- **FR-017**: Core MUST hold one runbook for the overlay's setup: the service account and its
  token's scopes (who does each step), the `gh api` commands creating the Environment `jira` with
  the deployment branches `develop` and `main` and the secret `JIRA_TOKEN`, the optional variable
  `JIRA_USER`, and running `bootstrap` locally and in the workflow.
- **FR-018**: `docs/tech.md`, `docs/architecture.md` and `docs/structure.md` MUST describe the bot,
  its files and its workflow, citing FR-49 and ADR-0078.

### Key Entities

- **Jira target**: the site, the project key and the label from the profile, and the cloudId read
  from the site.
- **Bootstrap report**: for each check (project, states, hierarchy, permissions, resolutions, link
  type, scope) the facts found, the gaps and the warnings; the overall status.
- **Pin**: the source URL, the upstream file's sha256, the date and the extract of operations and
  schemas.
- **Fake Jira project**: the trial project's shape – issue types, their statuses and hierarchy
  levels, resolutions, link types, the account's permissions and the token's scopes – each
  changeable by a test.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: `bootstrap` against the fake trial project reports no gap; removing any one required
  state, type level, permission, resolution, link type or scope yields gaps that all name that
  element, exactly one except where a later check depends on it (a missing issue type is missing
  from the create metadata too; without `CREATE_ISSUES` the create metadata is empty) – one test
  per element.
- **SC-002**: A dry-run sends zero write requests, counted by the fake Jira.
- **SC-003**: With `external-tracker` absent or `none`, the bot sends zero requests in every mode.
- **SC-004**: 100% of the requests the bot sends in the tests match an operation of the pinned
  description, and 100% of the fake's responses match the pinned response schemas.
- **SC-005**: No CI workflow, merge train script or other managed workflow contains a Jira call or
  `JIRA_TOKEN`.
- **SC-006**: A product made by `factory init` has the workflow and the script; the template smoke
  passes.

## Assumptions

- The trial project (a Jira Free site) is company-managed with the 10 states of ADR-0081 for the
  types in use, the type Initiative and a platform account; the fake Jira takes that shape.
- The trial runs before any product turns the overlay on: the maintainer runs `bootstrap` locally
  against a directory whose `.factory/factory.yaml` names the trial project.
- The workflow's checks of issues, branches and pull requests (US-36) need no GitHub token beyond
  the default read-only one in this item.
- Python 3 on GitHub-hosted runners is enough; the bot needs no package.
- Adding a managed workflow and a managed script is not breaking for products (ADR-0074): a
  product without `external-tracker: jira` runs only the profile job.
- Workflow transitions cannot be read without an administrator, so `bootstrap` checks states, not
  transitions; a missing transition path is found per ticket by the projection (US-36, ADR-0081).
- The label's uniqueness in the project is checked at run time by the projection (US-36), not by
  `bootstrap`.

## Sources *(mandatory)*

| Source | Reference | Used for |
|---|---|---|
| #424 | User Story, 2026-12-09 | scope, acceptance |
| US-35 | `docs/roadmap.md`, epic E8 (#414) | the roadmap item |
| FR-49 | `docs/requirements/requirements.md`, accepted | one bot, its modes, dry-run, no LLM, no commit, no Jira from CI and the merge train, what `bootstrap` reports |
| ADR-0078 | accepted 2026-12-09 | the overlay, the platform account, the Environment `jira`, the schedule, `bootstrap`, the contract test |
| ADR-0079 | accepted 2026-12-09 | the intake type Initiative with Task as fallback, the link type "relates to" |
| ADR-0081 | accepted 2026-12-09, "States", "Resolutions" | the 10 states, the resolutions |
| ADR-0074 | accepted | the breaking-change self-assessment |
| #421 | US-34, `generator/factory/profile.py`, spec 416 | the profile keys and their rules |
| https://developer.atlassian.com/cloud/jira/platform/swagger-v3.v3.json | fetched 2026-12-09, sha256 `eee1376c7ae4bc574f6281305a86394d7cf5c2a65c04d5d7e619ca9e6f5fd1ef` | the pinned Jira Cloud REST OpenAPI |
| https://support.atlassian.com/user-management/docs/manage-api-tokens-for-service-accounts/ | 2026-12-09 | scoped tokens through the gateway, Bearer or Basic |
| Feature grilling | maintainer, 2026-12-09 (Clarifications) | authentication, scope probes, gap rules, the pin's form, the modes in this item, the schedule, distribution, the local target, the runbook |
