# Data model: GitHub rulesets on `main` and `develop`

## Ruleset (one per protected branch)

| Field | `develop` | `main` |
|---|---|---|
| `name` | `ai-factory: develop` | `ai-factory: main` |
| `target` | `branch` | `branch` |
| `enforcement` | `active` (`disabled` with `--disable`) | same |
| `bypass_actors` | `[]` | `[]` |
| `conditions.ref_name` | include `refs/heads/develop`, exclude none | include `refs/heads/main`, exclude none |
| rule `deletion` | yes | yes |
| rule `non_fast_forward` | yes | yes |
| rule `pull_request` | 0 approvals, the four review booleans `false`, `allowed_merge_methods: [squash]` | same, `[merge, squash]` |
| rule `required_status_checks` | `strict_required_status_checks_policy: true`, `do_not_enforce_on_create: true`, the derived checks | `strict…: false`, same otherwise |

Identity: the name; the script never touches a ruleset of another name and names any other active ruleset that
covers the branch.

## Required check

`{"context": <displayed job name>, "integration_id": 15368}` – sorted by `context`, unique.

## Derivation input (per workflow file)

- `on:` – string, list or mapping; only `pull_request` matters. Its `branches`, `branches-ignore`, `types`;
  `paths`, `paths-ignore` refuse.
- `jobs.<id>` – `name` (or the id), `strategy.matrix` (fixed lists only), `uses` (refused).

## Plan (the script's result before any write)

Per branch one action: `create`, `update` (with the changed fields named), `unchanged`, or – with `--disable` –
`disable` / `unchanged` when already disabled. `--disable` of a ruleset that does not exist is an error.

## State transitions

absent → active (run) · active → active (re-run, maybe with new checks) · active → disabled (`--disable`) ·
disabled → active (run).
