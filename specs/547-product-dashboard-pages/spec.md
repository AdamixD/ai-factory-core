# Feature Specification: The product dashboard snapshot on GitHub Pages (#547)

**Feature Branch**: `feat/547-product-dashboard-pages`

**Created**: 2026-12-11

**Status**: Draft

**Input**: Task #547, roadmap item T-86 of epic E7 (#379). Core publishes its dashboard snapshot on
GitHub Pages from CI (FR-33, ADR-0062); US-17 (#541) ships the dashboard to products as a pinned
release bundle in `.factory/dashboard/` and makes `scripts/factory_dashboard.py` a managed file, with
the local mode without Node. This item completes FR-33's snapshot part for products: a managed
product workflow builds the snapshot and publishes it with the bundle to Pages, and the Pages setting
becomes a step of the setup list (FR-60, ADR-0101).

## Clarifications

### Session 2026-12-11 (feature grilling; the coordinator as the maintainer's proxy for E7)

- Q: Can a private product publish Pages under its plan? → A: no, whatever its plan: ADR-0062 decides
  by the repository's visibility, not the plan (on Pro and Team a private repository's Pages site is
  public). A private product's snapshot is the run's artefact and the local mode; its setup step for
  Pages is not applicable, with the reason "a private repository never publishes to Pages (core
  ADR-0062)".
- Q: What is the workflow? → A: a managed file of the common layer, the product's
  `.github/workflows/dashboard.yml`, `name: dashboard`, with two jobs named like core's,
  `Dashboard snapshot` and `Dashboard on Pages`, and no application job (no Node). Triggers as FR-33
  and core: a pull request into `develop` or `main` that opens, updates, reopens or closes (an
  artefact only), a push to `develop` or `main` and a manual dispatch (artefact and Pages). The
  snapshot is `develop`'s state except on a pull request (its merge state), with the full history.
  Read-only permissions as core's snapshot. Core keeps its own workflow, built from source; it is not
  a managed copy. At its next run the rulesets script makes both jobs required checks of the product.
- Q: What is published? → A: the installed bundle plus the snapshot document `dashboard.json`
  written next to its `index.html`, in a directory of the run; no contract check in products (the
  document's generator and the bundle come from the same core release, pinned by the same lock and
  checked by `Core sync`).
- Q: And without an installed bundle? → A: the snapshot job still builds the document and uploads it
  alone as the artefact, says that the bundle is missing and names the sync, and publishes nothing;
  the run passes (as US-17: a release without the asset is not an error).
- Q: And a public product whose Pages is not set up yet? → A: before publishing the snapshot job asks
  GitHub with the run's token whether Pages is set to build from GitHub Actions; when it is off or
  builds from a branch, the run names the setup step and its runbook, publishes nothing and passes;
  when the question itself fails, the same skip with the cause. A setting never turns a run red.
- Q: From which branch does it publish? → A: only from a push to `develop` or a dispatch on
  `develop`. A push to `main` builds the artefact only: the snapshot is `develop`'s state anyway,
  and the `github-pages` environment GitHub creates lets only the default branch (`develop`) deploy.
- Q: The setup step? → A: id `pages`, after `rulesets` and before `jira`, actor `agent`. The one
  action: `gh api --method POST repos/<owner>/<repo>/pages -f build_type=workflow` (`--method PUT`
  with the same field when a site built from a branch exists), run only after the yes of the person
  in the session that runs the step (ADR-0100; a relayed yes does not count). The check: GitHub's
  Pages site of the repository builds from GitHub Actions, and when the environment `github-pages`
  has custom branch policies, `develop` is one of them. Not applicable: a private repository, or a
  repository without the dashboard workflow (before the sync that brings it). The visibility comes
  from the repository read the setup list already makes; offline the step is unknown. Core: the
  same check (done today). The runbook section: `docs/runbooks/product-sync.md#the-dashboard-on-pages`.
  The agent guard (`scripts/hooks/agent_guard.json`) and the deny list of `.claude/settings.json`
  do not block that command, and it is not allow-listed (Claude Code asks before it runs), so the
  step stays an agent step; it is not a human step as Bug #568 made the first push.
- Q: New requirement or ADR? → A: none: FR-33 covers every repository, ADR-0062 decided publication
  and distribution, ADR-0101 the setup list; FR-33 stays `accepted` (US-18 is still planned). The
  roadmap gains row T-86 in E7, `done`.
- Q: Breaking (ADR-0074)? → A: no: a product green before the sync stays green without a change of
  its own. The pull request says what a product does: if public, run the setup step `pages`;
  optionally re-run the rulesets script to require the two new checks; if private, nothing.
- Q: Which files? → A: the new managed workflow and its one `managed:` line, the step in
  `scripts/factory_status.py`, the tests, one row of the setup wizard's steps, the product-sync
  runbook and the local lines of `docs/tech.md` and `docs/structure.md`, the roadmap row; not the
  dashboard application, `scripts/factory_dashboard.py`, the product template docs or core's own
  dashboard workflow.

### Session 2026-12-11 (clarify; the coordinator as the maintainer's proxy for E7)

- Q: When Pages builds from GitHub Actions but the environment `github-pages` was changed by hand so
  that `develop` may not deploy, does the workflow check that and skip, or does the Pages job fail?
  → A: the workflow checks only Pages' build type; such an environment fails the Pages job red. It
  is the one deliberate exception to FR-007's "a setting never turns a run red": GitHub's default
  environment always lets the default branch (`develop`) deploy, so only a deliberate wrong setting
  reaches it, and that should be loud. The failure's error names the setup step `pages` and its fix
  (add `develop` to the environment's deployment branches).

## User Scenarios & Testing *(mandatory)*

### User Story 1 - A public product publishes its dashboard on Pages (Priority: P1)

The maintainer of a public product whose Pages builds from GitHub Actions merges a pull request into
`develop`. The product's dashboard workflow builds the snapshot of `develop` and publishes it with
the installed dashboard bundle; the product's Pages address shows the dashboard of the product, as
core's address shows core's.

**Why this priority**: it is FR-33's snapshot part for products, the item's purpose.

**Independent Test**: in a product generated by `factory init` with an installed bundle, run the
snapshot job's steps: the site directory holds the bundle's files unchanged plus `dashboard.json`
next to `index.html`, and the Pages job runs only for a push to or a dispatch on `develop` of a
public repository whose Pages check passed.

**Acceptance Scenarios**:

1. **Given** a public product with the bundle installed and Pages building from GitHub Actions,
   **When** a push to `develop` runs the workflow, **Then** the snapshot job uploads the site (the
   bundle plus `dashboard.json`) as the run's artefact and as the Pages artefact, and the Pages job
   publishes it.
2. **Given** the same product, **When** the workflow is dispatched on `develop`, **Then** it
   publishes as in scenario 1.
3. **Given** the same product, **When** a push to `main` runs the workflow, **Then** the snapshot
   job uploads the artefact and nothing is published.
4. **Given** the same product, **When** a pull request into `develop` opens, updates, reopens or
   closes, **Then** the snapshot of the pull request's merge state is uploaded as the artefact,
   nothing is published and no step runs with a write token.
5. **Given** a published site, **When** someone opens its address, **Then** the page loads
   `dashboard.json` from the same directory, and FR-54's live pull requests work as in core.

---

### User Story 2 - A private product never publishes (Priority: P1)

The maintainer of a private product syncs the version that brings the workflow. Every run still
builds the snapshot as an artefact, but nothing is ever published to Pages, whatever the plan.

**Why this priority**: publishing a private repository's data on a public site is the one harm this
item must not cause (ADR-0062, FR-33).

**Independent Test**: read the workflow's conditions: the Pages artefact and the Pages job require a
repository that is not private; the setup list reports `pages` as not applicable for a private
repository.

**Acceptance Scenarios**:

1. **Given** a private product, **When** a push to `develop` runs the workflow, **Then** the
   snapshot job uploads the artefact, no Pages artefact is uploaded and the Pages job does not run.
2. **Given** a private product, **When** the setup list is read online, **Then** the step `pages` is
   `n/a` with the reason "a private repository never publishes to Pages (core ADR-0062)", and GitHub
   is not asked about Pages.

---

### User Story 3 - The setup list carries the Pages setting (Priority: P1)

A public product's maintainer opens a session; the router's setup list shows the step `pages` as
`todo` with the reason while Pages is off, builds from a branch, or its environment does not let
`develop` deploy. The setup wizard names the one action, runs it after the maintainer's yes, and the
list read again shows `done`.

**Why this priority**: without it the workflow publishes nothing and nobody is told why.

**Independent Test**: the state script against a stubbed GitHub: each Pages answer gives the
expected state and reason; offline the step is unknown.

**Acceptance Scenarios**:

1. **Given** a public product whose repository has no Pages site, **When** the setup list is read,
   **Then** `pages` is `todo`, reason "Pages is off", runbook
   `docs/runbooks/product-sync.md#the-dashboard-on-pages`.
2. **Given** a Pages site that builds from a branch, **Then** `todo`, reason "Pages builds from a
   branch, not GitHub Actions".
3. **Given** a site that builds from GitHub Actions and an environment `github-pages` whose custom
   branch policies do not include `develop`, **Then** `todo`, reason "the environment github-pages
   does not let develop deploy".
4. **Given** a site that builds from GitHub Actions and either no `github-pages` environment, one
   without custom branch policies, or one whose policies include `develop`, **Then** `done`.
5. **Given** a repository without `.github/workflows/dashboard.yml`, **Then** `n/a` with the reason
   that no dashboard workflow is installed, and GitHub is not asked.
6. **Given** a marking of `pages` in the profile's `setup-not-applicable`, **Then** `n/a` with the
   marking's reason (as every step).
7. **Given** GitHub unreadable (offline or a failed call other than the answers above), **Then** the
   step is unknown with the cause, never `todo` or `done`.
8. **Given** core, **When** its setup list is read, **Then** `pages` is checked the same way (`done`
   for core today).

---

### User Story 4 - A product without a bundle or without Pages stays green (Priority: P2)

A product synced from a release without the dashboard asset, or a public product whose maintainer has
not set Pages yet, gets the workflow with the sync; its runs pass and say what is missing.

**Why this priority**: the change must not turn any product red (not breaking, ADR-0074).

**Independent Test**: run the snapshot job's shell steps with a stub `gh` and a product tree without
`.factory/dashboard/index.html`, and with Pages answers off, from a branch and failing.

**Acceptance Scenarios**:

1. **Given** a product without `.factory/dashboard/index.html`, **When** the workflow runs on a push
   to `develop`, **Then** the artefact holds `dashboard.json` alone, a notice says that no dashboard
   bundle is installed and names the sync from a core release that ships it, nothing is published
   and the run passes.
2. **Given** a public product with the bundle whose Pages is off or builds from a branch, **When** a
   push to `develop` runs the workflow, **Then** a notice names the setup step `pages` and its
   runbook, nothing is published and the run passes.
3. **Given** the Pages question fails (a status other than 404, the network), **Then** a notice
   gives the cause, nothing is published and the run passes.

---

### Edge Cases

- A pull request from a fork: the workflow runs with the read-only token of the pull request event,
  builds the artefact and never publishes (no `pull_request_target`, no `workflow_run`).
- A dispatch on a branch other than `develop`: the snapshot is still `develop`'s state, but nothing
  is published (only `develop` may deploy to `github-pages`).
- A product that already has its own `.github/workflows/dashboard.yml`: product sync reports a
  conflict as for any managed path a product edited (ADR-0021); the product resolves it in a pull
  request.
- Concurrent runs: one snapshot per pull request or ref at a time (a newer run cancels the older);
  Pages deployments never cancel one another.
- GitHub unavailable while the snapshot document is built: the document records it as data and the
  run continues (FR-60); only a crash of the script fails the snapshot job.
- An environment `github-pages` changed by hand so that `develop` may not deploy: the Pages job fails
  red with an error naming the setup step `pages` and its fix (the one exception to FR-007).
- The setup list's step ids change for readers: the wizard's table, the dashboard (the contract keeps
  `status.setup` open) and the router see one more step; the relative order of the other steps does
  not change.

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: The common layer MUST ship a managed workflow that a product receives as
  `.github/workflows/dashboard.yml` through `factory init` and product sync; core MUST NOT receive
  it as a managed copy.
- **FR-002**: The workflow MUST run on a pull request into `develop` or `main` (opened, updated,
  reopened, closed), on a push to `develop` or `main` and on a manual dispatch, and MUST NOT use
  `pull_request_target` or `workflow_run`.
- **FR-003**: The snapshot job MUST build `dashboard.json` with the managed
  `scripts/factory_dashboard.py` in snapshot mode from `develop` (a pull request: its merge state)
  with the full history, without Node, reading GitHub with the run's read-only token.
- **FR-004**: When `.factory/dashboard/index.html` exists, the site MUST be every file of
  `.factory/dashboard/` unchanged plus `dashboard.json` beside `index.html`; otherwise the site MUST
  be `dashboard.json` alone and the run MUST say that no bundle is installed and name the sync.
- **FR-005**: Every run MUST upload the site as the artefact `dashboard-snapshot`.
- **FR-006**: The Pages artefact MUST be uploaded, and the Pages job MUST run, only when all hold:
  the repository is not private; the event is a push to `develop` or a dispatch on `develop`; the
  bundle is installed; GitHub answered that Pages builds from GitHub Actions.
- **FR-007**: When Pages is off, builds from a branch, or its state cannot be read, the run MUST name
  the cause, the setup step `pages` and its runbook, publish nothing and pass. The one exception: an
  environment `github-pages` that does not let `develop` deploy is not checked by the workflow; the
  Pages job then fails, and its error MUST name the setup step `pages` and its fix (add `develop` to
  the environment's deployment branches).
- **FR-008**: The workflow's default permissions MUST be read-only; only the Pages job MUST hold
  `pages: write` and `id-token: write`, and it MUST deploy to the environment `github-pages`.
- **FR-009**: The setup list MUST hold the step `pages` (actor `agent`) after `rulesets` and before
  `jira`, without changing the other steps' ids, actors or relative order.
- **FR-010**: The step `pages` MUST be `n/a` for a private repository (reason "a private repository
  never publishes to Pages (core ADR-0062)"; an internal one: "an internal repository …") and for a repository without
  `.github/workflows/dashboard.yml`, and MUST honour the profile's marking like every step.
- **FR-011**: Otherwise the step MUST be `done` when the repository's Pages site builds from GitHub
  Actions and the environment `github-pages`, when it has custom branch policies, includes `develop`;
  `todo` with the reasons "Pages is off", "Pages builds from a branch, not GitHub Actions" or "the
  environment github-pages does not let develop deploy"; unknown with the cause when GitHub does not
  answer. The setup list MUST read the repository's visibility in the call it already makes.
- **FR-012**: The setup wizard's steps MUST name the step's one action, that it runs only after the
  yes of the person in the session running the step (ADR-0100), and its check.
- **FR-013**: The product-sync runbook MUST gain the section "The dashboard on Pages": what the
  workflow does, the Pages setting and its command, the private-repository rule and what a run's
  notices mean.
- **FR-014**: The pull request MUST say it is not breaking and what a product does after the sync.

### Key Entities

- **Product dashboard workflow**: the managed `.github/workflows/dashboard.yml` of a product; two
  jobs, `Dashboard snapshot` and `Dashboard on Pages`.
- **Site**: the directory a run uploads – the installed bundle plus `dashboard.json`, or the document
  alone.
- **Setup step `pages`**: an entry of the setup list (`id`, `actor`, `check`, `runbook`, `state`,
  `reason`).

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: A public product with the bundle and Pages set publishes its dashboard on every push to
  `develop`, with no Node step in the workflow.
- **SC-002**: 0 Pages publications from a private repository, a pull request, `main` or a branch
  other than `develop` (by the workflow's conditions, checked by a test).
- **SC-003**: 0 failed runs caused by a missing bundle, Pages being off or building from a branch, or
  a failed Pages question (checked by running the job's steps against each case); the only setting
  that fails a run is a `github-pages` environment that forbids `develop`, and its error names the
  setup step `pages`.
- **SC-004**: The setup list gives the expected state and reason for each of the eight scenarios of
  User Story 3, and adds at most three GitHub calls for the step (the third only when the
  environment has custom branch policies).
- **SC-005**: A product generated by `factory init` holds the workflow, and `factory sync --check`
  passes on it.

## Assumptions

- Products' GitHub-hosted runners have Python 3 (the managed CI already relies on it).
- The bundle that US-17 installs is a complete static site: built with relative paths, it reads
  `./dashboard.json` (as core's Pages site does).
- GitHub creates the `github-pages` environment when Pages is set to build from GitHub Actions, with
  the default branch allowed; a product's default branch is `develop` (bootstrap).
- A repository's Pages state is readable with the run's token holding `pages: read`.

## Sources *(mandatory)*

**Jira**: –

| Source | Reference | Used for |
|---|---|---|
| #547 | issue body, 2026-12-11 | scope: the workflow, the setup step, the docs |
| T-86 | `docs/roadmap.md`, E7 (#379) (row added by this item) | roadmap item |
| #541 | US-17, merged in 4f17844f | the bundle in `.factory/dashboard/`, the managed `factory_dashboard.py` |
| FR-33 | `docs/requirements/requirements.md` (accepted) | the snapshot on PR and push; no Pages for a private repository |
| FR-54 | `docs/requirements/requirements.md` (implemented) | live pull requests on the published page |
| FR-60 | `docs/requirements/requirements.md` (accepted) | the setup list |
| FR-07 | `docs/requirements/requirements.md` (implemented) | managed files through product sync |
| ADR-0062 | "Publication", "Distribution to products" (accepted) | visibility rule, no Node in products |
| ADR-0101 | accepted | the setup list's steps and wizard |
| ADR-0100 | accepted | the yes of the person in the session that runs a gated step |
| ADR-0021 | accepted | managed files and conflicts |
| ADR-0064 | accepted | the sync pull request |
| ADR-0074 | accepted | not breaking |
| ADR-0089 | accepted | the rulesets script requires jobs of `pull_request` workflows |
| ADR-0098 | accepted | core's managed copies (this workflow is not one) |
| Feature grilling | 2026-12-11, the coordinator as the maintainer's proxy for E7 | the decisions under Clarifications |
