# Feature Specification: Product sync workflow on a core release

**Feature Branch**: `feat/266-sync-workflow`

**Created**: 2026-12-07

**Status**: Draft

**Input**: Issue #266 (type User Story, US-25 of core's roadmap, epic E3 #183, after US-13 #199).
A core workflow on a release opens or updates the sync pull request in every product of a
product list kept in core, with short-lived installation tokens of a GitHub App owned by the
maintainer (ADR-0021, "Trigger" and "Credentials"). It wraps US-13's product-mode
`generator/factory_sync.py --pr` in CI and does not change it. Also takes deferred finding
R4-1 of #268 (the merge train requires the `pull_request_target` run of `Core sync`). FR-07
keeps the status the maintainer sets.

## Clarifications

### Session 2026-12-07 (maintainer, feature grilling of #266)

- Q: Trigger? → A: `release: types: [published]` (and `workflow_dispatch`), not a tag push:
  `scripts/release.py publish` pushes the tag before it publishes the Release, and US-13's
  guard refuses a tag without a published Release (ADR-0060). This is within ADR-0021 ("a
  workflow on a release tag").
- Q: Product list? → A: `.github/sync-products.json`, JSON
  `{"schema": 1, "products": [{"repository": "AdamixD/ai-factory-formula-maker"}]}`; it
  starts with formula-maker, so release v0.2.0 confirms ADR-0021 (vault F3.6) on the pilot.
- Q: The list check ("each entry a repository the App is installed on")? → A: core pull
  request CI checks only the format (no App key in pull request CI). The sync workflow's
  preflight, before any sync, asks the App for its installation's repositories and fails the
  whole run, naming every list entry the App is not installed on.
- Q: Deferred finding R4-1 of #268? → A: taken into US-25: the merge train
  `scripts/merge-pr.sh` (managed into products) refuses to merge when the base branch has
  `.github/workflows/core-sync.yml` and the head's `Core sync` check run does not come from a
  `pull_request_target` run of that workflow, or another check run named `Core sync` comes from
  another workflow or app. Noted in the runbook and in ADR-0064 (proposed; one added
  sentence, not rewritten). #268 R4-1 is resolved here.

### Design (coordinator, within ADR-0021 and ADR-0064)

- Workflow `.github/workflows/product-sync.yml`, name `Product sync`. `workflow_dispatch`
  inputs: `tag` (required, `vX.Y.Z`), `dry_run` (boolean, default true: sync runs without
  `--pr`, the job prints the diff stat of the product's working tree and never pushes),
  `product` (optional, one list entry). On `release` the tag is the Release's `tag_name`, never
  a dry run; a tag that is not `vX.Y.Z` and a prerelease or draft Release are refused.
  `GITHUB_TOKEN` has `contents: read` only. Concurrency group per tag, no cancel in progress.
- Job `preflight`: validates the list with `scripts/ci/sync_products.py` (standard library:
  `check`, `matrix [--product]`, `preflight --installed <json>`), creates an App token for
  the list's owner, lists `/installation/repositories` and compares. All entries share one
  owner; each entry is `<owner>/ai-factory-<name>`, unique, never `ai-factory-core`.
- Job `sync`: a matrix over the products, `fail-fast: false`. Per product an App token scoped
  to that one repository with `contents`, `pull-requests` and `issues` write. Core is checked
  out at the tag (all history and tags, no persisted credentials); the product with the App
  token. The git identity is the App's bot user. `uv run <core>/generator/factory_sync.py
  --root <core> --product <product> --pr` (no `--pr` on a dry run) with `GH_TOKEN` = the App
  token. Exit 1 (conflicts; the pull request is still opened) and 2 (refused) fail the job with
  an annotation naming the product and the cause; each product writes a step summary (the
  pull request or the dry-run diff stat). The App token never reaches a step that runs product
  code; core is the tag; the list is read from the workflow's revision.
- Acceptance F3.6 (a real tag opens a pull request in each product and product CI runs on it
  without manual approval) is verified only at the v0.2.0 release; this feature does not mark
  it done.

## User Scenarios & Testing *(mandatory)*

### User Story 1 - A published core release opens the sync pull requests (Priority: P1)

When the maintainer publishes a core Release `vX.Y.Z`, one workflow run checks out core at
that tag and, for every product of the list, runs product sync with `--pr` using an App token
for that product only; each product gets its sync issue, branch `sync/<N>-core-vX.Y.Z` and
pull request into `develop`.

**Why this priority**: the trigger of ADR-0021; without it FR-07 is not implemented.

**Independent Test**: the workflow-structure tests read the workflow (trigger, permissions,
tokens, `--pr` only outside a dry run); the full effect is confirmed at release v0.2.0.

**Acceptance Scenarios**:

1. **Given** a published Release `v0.2.0`, **When** the `release` event fires, **Then** the
   run syncs every listed product with `--pr`, one matrix job per product, and one failing
   product does not cancel the others.
2. **Given** a Release whose tag is not `vX.Y.Z`, or a prerelease, **When** the event fires,
   **Then** the run fails before any token is created and names the reason.
3. **Given** a product where sync reports conflicts (exit 1), **Then** its pull request is
   still opened, the job fails with an annotation naming the product and "conflicts", and the
   step summary links the runbook.
4. **Given** a sync refused by US-13's guard (exit 2), **Then** the job fails with an
   annotation naming the product and "refused".

---

### User Story 2 - The maintainer tries a sync without writing (Priority: P1)

The maintainer dispatches the workflow with a tag; by default it is a dry run: sync writes
only the runner's product checkout, and the step summary shows the diff stat. With
`dry_run: false` it opens the pull requests (the rerun path after a failure); `product`
limits the run to one list entry.

**Why this priority**: the first run after setting up the App, and the recovery path.

**Independent Test**: the workflow test checks that `dry_run` defaults to true and that `--pr`
is passed only when it is false; `sync_products.py matrix --product` is unit-tested.

**Acceptance Scenarios**:

1. **Given** a dispatch with only `tag`, **Then** no push, issue or pull request is made.
2. **Given** `product` naming an entry not in the list, **Then** the preflight fails naming it.
3. **Given** a malformed `tag` input, **Then** the run fails before any token is created.

---

### User Story 3 - The product list is checked (Priority: P1)

The list's format is checked in core pull request CI (no App key there); the workflow's
preflight fails the whole run when the App is not installed on a listed repository.

**Why this priority**: a product missing from the installation would otherwise fail late,
one job at a time, with a token error.

**Independent Test**: `scripts/tests/test_sync_products.py` with fixture JSON.

**Acceptance Scenarios**:

1. **Given** a list with a duplicate, two owners, `ai-factory-core`, a name without the
   `ai-factory-` prefix, an unknown key or schema, **Then** `check` fails naming each problem.
2. **Given** an installation list without a listed repository, **Then** `preflight` fails
   naming every missing entry; with all present it passes.

---

### User Story 4 - The merge train trusts only the base's `Core sync` (Priority: P2)

The sync exemption of ADR-0064 is safe only with `Core sync` run as on the base branch. The
merge train refuses a pull request whose `Core sync` check run does not come from a
`pull_request_target` run of `.github/workflows/core-sync.yml`, or where another check run of
that name comes from another workflow or app (#268 R4-1).

**Why this priority**: closes a gap of the exemption; branch protection is not enforced
(ADR-0002), so the train carries the rule.

**Independent Test**: `scripts/tests/test_merge_pr_core_sync.sh` with a fake `gh`.

**Acceptance Scenarios**:

1. **Given** a base without `core-sync.yml` (core itself, or a product before its first sync),
   **Then** the train merges as before.
2. **Given** a base with it and a green `Core sync` from a `pull_request_target` run of that
   file, **Then** the train merges.
3. **Given** a green `Core sync` job from a `pull_request` run of `ci.yml`, or a second
   `Core sync` check run from another app, or no `Core sync` at all, **Then** the train refuses
   (exit 1) and merges nothing.

### Edge Cases

- Rerun after a failure: rerun the failed job, or dispatch with the tag, `dry_run: false` and
  `product`; US-13 reuses the issue, branch and pull request.
- A product already at the tag: sync reports "already matches", no pull request; the job passes.
- Two runs for the same tag (release plus a dispatch): the concurrency group queues the second.
- The App lacks the `issues` permission: the token step fails for each product; the runbook
  lists the permissions.
- The list is read from the revision the workflow runs from (the release tag's commit for
  `release`, the dispatched ref for `workflow_dispatch`), never from the product.

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: `.github/workflows/product-sync.yml` (`Product sync`) MUST run on `release`
  `published` and on `workflow_dispatch` (inputs `tag`, `dry_run` default true, `product`), and
  on no `pull_request*` or `push` event.
- **FR-002**: The tag MUST match `^v\d+\.\d+\.\d+$`; a prerelease or draft Release MUST stop
  the run; a `release` run is never a dry run.
- **FR-003**: `GITHUB_TOKEN` MUST have `contents: read` only; the App private key MUST appear
  only in the App-token steps; every action MUST be pinned by a full commit SHA.
- **FR-004**: `scripts/ci/sync_products.py` MUST validate the list (schema 1, unique entries
  `<owner>/ai-factory-<name>`, one owner, not `ai-factory-core`, no unknown keys), print the
  matrix (optionally one product) and compare it with an installation's repositories.
- **FR-005**: The preflight MUST fail the run, naming every listed repository the App is not
  installed on, before any product is synced.
- **FR-006**: Each product MUST be synced in its own matrix job with an App token scoped to
  that repository (`contents`, `pull-requests`, `issues` write), the App's bot as git author,
  core checked out at the tag without persisted credentials.
- **FR-007**: Exit 1 and 2 of the sync MUST fail the job with an annotation naming the
  product and the cause; every job MUST write a step summary.
- **FR-008**: `scripts/merge-pr.sh` MUST refuse (exit 1) when the base has
  `.github/workflows/core-sync.yml` and the head's `Core sync` check runs are missing, or any
  of them is not from the GitHub Actions app in a `pull_request_target` run of that file; it
  MUST refuse when it cannot read whether the base has the file.
- **FR-009**: Core CI MUST check the list format; the runbooks (`product-sync.md`, new
  `sync-app.md`), `docs/tech.md`, `docs/structure.md` and ADR-0064 MUST describe the workflow,
  the App and the merge-train rule.

### Key Entities

- **Product list** `.github/sync-products.json`: `{"schema": 1, "products": [{"repository": "<owner>/ai-factory-<name>"}]}`.
- **Sync App**: GitHub App `ai-factory-sync` of the maintainer; variable `SYNC_APP_CLIENT_ID`,
  secret `SYNC_APP_PRIVATE_KEY` in core.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: Publishing a core Release opens or updates one sync pull request per listed
  product in one workflow run, and product CI runs on each without manual approval (ADR-0021
  confirmation, vault F3.6) – verified only at release v0.2.0, not by this feature.
- **SC-002**: The unit and shell tests of FR-001–FR-008 pass in core CI.
- **SC-003**: A dispatch with only a tag changes no product repository.

## Assumptions

- The App is registered and installed on `AdamixD/ai-factory-formula-maker`; the variable and
  secret exist (issue #266 comment, 2026-12-06). The App's permissions must include Issues
  read and write (ADR-0064); the owner adds it if missing (`docs/runbooks/sync-app.md`).
- Core is public (ADR-0046): the installation token of a product can read core's Release
  for US-13's guard, and the sync job fetches core without credentials.
- Pull requests opened with an App installation token start product workflows normally
  (ADR-0021).
- US-13's command and exit codes are unchanged (spec 199 plan I1).

## Sources *(mandatory)*

| Source | Reference | Used for |
|---|---|---|
| Maintainer | feature grilling of #266, 2026-12-07 | trigger, list, list check, R4-1 |
| #266, #268, #199 | issues (US-25, deferred findings of US-13, US-13) and the #266 comment on the App set-up | scope, R4-1, App id and secrets |
| ADR-0021, ADR-0060, ADR-0064, ADR-0002, ADR-0046 | `docs/adr/` | trigger, credentials, Release guard, exemption, merge train, public core |
| `specs/199-sync-pr/plan.md` I1 | `develop` at 01c5f1f | the command, its options and exit codes |
| `scripts/release.py`, `scripts/merge-pr.sh`, `stacks/common/managed/core-sync.yml` | `develop` at 01c5f1f | publish order, the train, the `Core sync` workflow |
| actions/create-github-app-token | https://github.com/actions/create-github-app-token v3.4.0 (f418cff399f7aef4c2f0ad47e25ca7a6abbdd6fc), checked 2026-12-07 | inputs `client-id`, `owner`, `repositories`, `permission-*`; outputs `token`, `app-slug` |
| GitHub REST: check runs, workflow runs, installation repositories | https://docs.github.com/en/rest (checked 2026-12-07) | `app.slug`, `check_suite.id`, `actions/runs?check_suite_id=`, `event`, `path`; `GET /installation/repositories` |
