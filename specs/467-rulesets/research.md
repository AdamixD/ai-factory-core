# Research: GitHub rulesets on `main` and `develop`

## R1 The rulesets API (read 2026-12-10, https://docs.github.com/en/rest/repos/rules)

- **Decision**: `GET repos/<r>/rulesets?includes_parents=true` lists the rulesets that apply (with
  `id`, `name`, `enforcement`, `target`, `conditions`, `rules`); a ruleset is found by its name. `POST
  repos/<r>/rulesets` creates; `PUT repos/<r>/rulesets/<id>` replaces. The body: `name`, `target: branch`,
  `enforcement: active|disabled`, `bypass_actors: []`, `conditions.ref_name {include: ["refs/heads/<branch>"],
  exclude: []}`, `rules`:
  - `{"type": "deletion"}`, `{"type": "non_fast_forward"}`;
  - `{"type": "pull_request", "parameters": {"required_approving_review_count": 0, "dismiss_stale_reviews_on_push":
    false, "require_code_owner_review": false, "require_last_push_approval": false,
    "required_review_thread_resolution": false, "allowed_merge_methods": [...]}}` (the five booleans/count are
    required by the API);
  - `{"type": "required_status_checks", "parameters": {"strict_required_status_checks_policy": <bool>,
    "do_not_enforce_on_create": true, "required_status_checks": [{"context": <name>, "integration_id": 15368}]}}`.
  No `creation` rule (ADR-0042).
- **Rationale**: the documented shapes; with parents, so an organisation ruleset that also covers a branch is
  named; only a ruleset of our name with `source_type: Repository` is ours to update.
- **Alternatives**: classic branch protection (rejected in ADR-0089).
- **Comparison**: the script compares the fields it writes – `enforcement`, `bypass_actors`, `conditions.ref_name`
  and each rule by `type` with the parameters it sets – so fields GitHub adds (`id`, `_links`, `source`, dates,
  `node_id`) or parameters it defaults do not make a difference. A list entry may omit `rules`, so the script reads
  `GET repos/<r>/rulesets/<id>` for the found ruleset before comparing.

## R2 Which checks are required

- **Decision**: per branch, every job of every workflow whose `on:` holds `pull_request` and whose filters admit
  every pull request into that branch:
  - `branches:` absent, or one of its patterns matches the branch; `branches-ignore:` absent or none matches;
  - `types:` absent, or it holds `opened` and `synchronize` (otherwise a new head may get no run; the workflow is
    named and its jobs are not required);
  - `paths:` or `paths-ignore:` under any trigger of `on:` → refusal of the workflow (ADR-0061, ADR-0089 "refuses a
    workflow with `paths:` under `on:`"; spec FR-005).
  The check name is the job's `name:`, else its id. A job with `strategy.matrix` of fixed lists gets one check
  per combination, named `<name> (<v1>, <v2>…)` in the order of the matrix keys (seen on core: `Template smoke
  (fastapi) (react fastapi)` for name `Template smoke (fastapi)` and matrix `stacks: [fastapi, react fastapi]`);
  `include`/`exclude` in the matrix, a matrix from an expression, `${{` in `name:`, and `uses:` (a reusable
  workflow, whose checks are `<caller> / <callee>`) are refused, naming the job.
  Names are deduplicated and sorted.
- **Rationale**: a skipped job reports `skipped`, which passes a required check (ADR-0061); a job that never
  reports blocks every merge. Verified on core's pull request #563 (2026-12-10): all 25 names derived for
  `develop` appear among its check runs, all from app id 15368 (`github-actions`).
- **Alternatives**: only jobs that run (evaluating `if:`) – rejected, `if:` expressions cannot be evaluated
  offline and skipped jobs pass anyway; reading the checks of a recent pull request – rejected, ADR-0089 derives
  from the workflows and a new repository has no pull request yet.
- **Pattern matching**: GitHub's branch filter patterns (`*`, `**`, `?`, `[]`, `!` negation in `branches:`)
  matched with a translation to a regular expression: `*` = any run without `/`, `**` = any run; a later `!pattern`
  removes a match. Only the two names `develop` and `main` are matched, so the subset is enough.

## R3 A plan without rulesets

- **Decision**: a `GET` of the list answered with HTTP 403 whose message says the feature needs an upgrade
  (`Upgrade to GitHub Pro or make this repository public`), or HTTP 403/404 on a private repository, means the plan
  offers none: the script prints that the convention of ADR-0002 applies and exits 0. Any other failure exits 1
  with GitHub's answer. `gh api` prints `gh: <message> (HTTP <code>)` on standard error; the script reads the code
  from there.
- **Rationale**: ADR-0002 recorded the 403 on GitHub Free; spec 513 reads 403/404 as `n/a` in the setup list.
  A 404 on a public repository means the repository is not there or not visible: an error.
- **Repository**: one `gh repo view [<repo>] --json nameWithOwner,isPrivate` call starts every run (it also names
  the default repository), so a 404 of a private repository (plan) is told from a missing repository.

## R4 Running without PyYAML

- **Decision**: `import yaml` inside a `try`; without it the script prints
  `uv run --no-project --with pyyaml==6.0.4 python scripts/setup_rulesets.py <args>` and exits 2 (clarified).
  Tests `skipUnless` PyYAML; CI runs them through `uv` (job `Generated files`), so they never skip there.
- **Alternatives**: a hand parser of workflow YAML – rejected, job names, matrices and flow lists make it fragile.

## R5 The emergency and the runbooks

- **Decision**: `--disable [develop|main]` (both when no branch) sends the current ruleset with
  `enforcement: disabled` and nothing else changed; a plain run sends `active`. Core's
  `docs/runbooks/merge-train.md` gets a section `Rulesets` (apply, re-run after a workflow change, emergency in
  four steps: open an issue with reason and start, `--disable`, do the one thing, re-run and close the issue with
  the end); the setup list's `rulesets` runbook points at `docs/runbooks/merge-train.md#rulesets` (products link to
  core's runbooks). The template's `bootstrap.md` gets the sub-step of step 6 and the same emergency step, without
  renumbering (clarified).

## R6 The setup list

- **Decision**: remove `rulesets` from `PENDING`; keep id, actor and check text; runbook as in R5. A missing
  ruleset becomes `todo` (gate `setup-incomplete`), 403/404 stays `n/a` (spec 513 FR-008).
