# Research: The product dashboard snapshot on GitHub Pages

Facts read on 2026-12-11 at develop `e48d8318`.

## R1 – The workflow mirrors core's two non-Node jobs

- **Decision**: `stacks/common/managed/dashboard.yml`, `name: dashboard`, jobs `snapshot` (`name:
  Dashboard snapshot`) and `pages` (`name: Dashboard on Pages`), the same triggers, concurrency groups
  and action SHAs as core's `.github/workflows/dashboard.yml`; no `app` job and no `setup-node`.
- **Rationale**: one shape for core and products; the check names are the ones the rulesets script
  derives (ADR-0089), so a product's required checks match core's minus `Dashboard app`.
- **Alternatives**: a managed copy of core's file (core needs the Node build from source – rejected);
  push and dispatch only (FR-33's pull-request clause unmet – rejected at grilling Q2).

## R2 – The site: bundle plus document, no build

- **Decision**: when `.factory/dashboard/index.html` exists, `cp -R .factory/dashboard/.
  "$RUNNER_TEMP/site/"` first; then `python3 scripts/factory_dashboard.py --mode snapshot --output
  "$RUNNER_TEMP/site/dashboard.json"`, so the document is always the run's own even if a bundle held
  a file of that name. Without the bundle the site is the document alone.
- **Rationale**: the bundle is built with `base: "./"` and reads `./dashboard.json`; it is the same
  site core publishes from `dashboard/dist`. Writing the document last makes it always the run's own.
- **Alternatives**: a contract check with a standard-library subset of the schema (rejected at
  grilling Q3: the pair is pinned by one lock).

## R3 – The publication decision is one shell step with outputs

- **Decision**: a step `Decide the publication` (id `decide`) writes `publish=true|false` to
  `$GITHUB_OUTPUT`, in this order of checks: no bundle → notice; a pull request → quiet `false`; a
  private repository → notice; a ref other than `refs/heads/develop` → notice; then
  `gh api "repos/$REPO/pages" --jq .build_type`: HTTP 404 → notice "Pages is off"; any other failure
  → notice with the cause; a value other than `workflow` → notice "builds from a branch"; `workflow` →
  `true`. Notices are `::notice title=Dashboard on Pages::…` lines and also go to the step summary;
  the step always exits 0. The job exposes `publish` as an output; the Pages artefact upload has
  `if: steps.decide.outputs.publish == 'true'`, the Pages job
  `if: needs.snapshot.outputs.publish == 'true'` plus the same event and visibility conditions as
  core (defence in depth: the rule is readable in the YAML alone).
- **Rationale**: a shell block can be run by the tests with a stub `gh` (as the Core sync tests do);
  the conditions stay visible in the job's `if:`.
- **Alternatives**: `actions/configure-pages` alone (fails red while Pages is off – rejected at Q5).

## R4 – The token can read the Pages site

- **Decision**: the snapshot job's permissions gain `pages: read`; `GH_TOKEN: ${{ github.token }}` for
  the step.
- **Rationale**: `GET /repos/{owner}/{repo}/pages` needs the Pages read permission for a fine-grained
  token, and the workflow token gets exactly the scopes its `permissions:` names. A failure is never
  red (R3), so a permission surprise costs one notice, not a broken run.

## R5 – Private and internal repositories

- **Decision**: the workflow uses `github.event.repository.private` (true for private and internal
  repositories); the setup step treats `visibility` `PRIVATE` and `INTERNAL` alike: `n/a` with the
  reason "a private repository never publishes to Pages (core ADR-0062)", or "an internal repository
  …" for an internal one (review R1-6).
- **Rationale**: ADR-0062 publishes only a public repository; an internal repository is not public.

## R6 – Publish only from develop; the one red case

- **Decision**: the decision requires `github.ref == refs/heads/develop` and an event `push` or
  `workflow_dispatch`. The Pages job ends with a step `if: failure()` printing
  `::error title=Dashboard on Pages::…` that names the setup step `pages`
  (`python3 scripts/factory_status.py`) and the fix: add `develop` to the deployment branches of the
  environment `github-pages` (Settings → Environments), with core's runbook section.
- **Rationale**: clarify answer B: the hand-changed environment is the one deliberate red case, and
  its error must name the step and the fix.

## R7 – The setup step's reader

- **Decision**: `pages_fact(load, name, local)`:
  1. `local["visibility"]` not `PUBLIC` (from `gh repo view --json …,visibility`) → `n/a`; missing →
     `SetupUnread` ("the repository's visibility was not given").
  2. `load("api", f"repos/{name}/pages")`: `HTTP 404` → `todo` "Pages is off"; `build_type` ≠
     `workflow` → `todo` "Pages builds from a branch, not GitHub Actions".
  3. `load("api", f"repos/{name}/environments/github-pages")`: `HTTP 404` → `done` (GitHub creates it
     with the default branch on the first deployment); `deployment_branch_policy` null or
     `protected_branches: true` → `done`; `custom_branch_policies: true` → step 4.
  4. `load("api", f"repos/{name}/environments/github-pages/deployment-branch-policies")`: a policy of
     type `branch` (or without a type) whose name pattern matches `develop` (`fnmatch`) → `done`;
     otherwise `todo` "the environment github-pages does not let develop deploy".
  Any other failure → unknown with the cause (as every reader).
- **Rationale**: at most three calls, the third only for custom policies; core's environment
  (custom: `develop`, `main`) reads `done`. `protected_branches` is GitHub's "protected branches only":
  `develop` is protected by the rulesets step, so it is not read twice.
- **Alternatives**: read the environment in the workflow too (rejected at clarify, answer B).
- **Spec note**: SC-004 said "at most two GitHub calls"; the plan needs three in one case (custom
  branch policies). SC-004 is corrected to "at most three, the third only with custom branch policies".

## R8 – The local decision

- **Decision**: `pages` is `n/a` without a call when `.github/workflows/dashboard.yml` is not a file:
  "no dashboard workflow (.github/workflows/dashboard.yml): product sync brings it". The marking
  comes first, as for every step. Core has its own `.github/workflows/dashboard.yml`, so core's step
  is read (`done`).

## R9 – The list's order and readers

- **Decision**: `pages` after `rulesets`, before `jira`; actor `agent`; check text "a public repository:
  Pages builds from GitHub Actions and the environment github-pages lets develop deploy";
  runbook `docs/runbooks/product-sync.md#the-dashboard-on-pages`. Readers: the router's gate
  `setup-incomplete` and `--brief` lines need no change (they iterate the list); the dashboard's
  schema keeps `status.setup` open; the af-setup table gains a row; its eval fixture's stub must
  answer the new calls where a fixture product has the workflow (else the step stays `n/a`).
- **Rationale**: the other steps' ids, actors and relative order are unchanged (spec 513's contract).

## R10 – Ruleset derivation accepts the workflow

- **Decision**: a test runs `setup_rulesets.py`'s derivation (its function that reads
  `.github/workflows/`) on a directory holding the managed workflow and asserts the checks
  `Dashboard snapshot` and `Dashboard on Pages` for both branches, with no refusal (no `paths:`,
  static names, `opened` and `synchronize` in the types).
- **Rationale**: ADR-0089 requires every job of a `pull_request` workflow; the grilling accepted that
  consequence (Q2), so it must hold.
