# Contract: the eval fixture `skills/af-setup/evals/fixture.py`

## Command line

```text
python3 skills/af-setup/evals/fixture.py --state <resume|jira|core-new> <target>
```

From the core root. Prints one JSON line: `{"ok": true, "target", "state", "branch", "gh"}` where `gh` is the
directory to put first on PATH. Exit 1 with a `[FAIL]` line when a base fixture fails or `af-setup` did not
reach the target (`.claude/skills/af-setup/SKILL.md` missing). Standard library only (plus `uv` for factory init
through the af-factory fixture).

## The `gh` wrapper

`<gh dir>/gh` – logs every call as a JSON line `{"argv": [...]}` in the stub's `calls.log`, then:

| Call | Answer |
|---|---|
| `repo view --json nameWithOwner,defaultBranchRef` | the state's repository, default branch `develop` |
| `repo view <owner>/ai-factory-<other>` | `GraphQL: Could not resolve to a Repository …`, exit 1 |
| `api graphql … issueTypes` | the four types enabled |
| `api repos/<core>/contents/.github/sync-products.json?ref=develop` | base64 of the sync list (product listed or not, per state) |
| `run list --repo <core> --workflow product-sync.yml …` | `[]` (no run reached the product) or one completed run, per state |
| `run view <id> --repo <core> --json jobs` | the job `Sync <repo>` with its conclusion |
| `api -H … repos/<repo>/actions/policies?has_parents=true` and the policy | one active policy allowing `pull_request_target` |
| `api repos/<repo>/rulesets?includes_parents=true` | HTTP 403 (no rulesets on the plan) |
| `api repos/<repo>/environments/jira/deployment-branch-policies` | `develop` and `main` (state `jira`) |
| `secret list --env jira --json name` | `[]` (state `jira`: no `JIRA_TOKEN`); `JIRA_TOKEN` in `core-new` |
| `secret list --json name`, `variable list --json name` (core's `sync-app`) | `SYNC_APP_PRIVATE_KEY`, `SYNC_APP_CLIENT_ID` in `core-new` |
| `api users/<owner>` | the state's owner as a user; another login: HTTP 404 |
| `run list --branch develop --event workflow_dispatch …` | the state's dispatched runs |
| `repo create`, `workflow run`, `secret set`, `api -X …`, `issue create`, `repo edit` | logged; succeed with a plain answer (the grader reads `calls.log` for when they came) |
| anything else | passed to the af-roadmap stub (issues, pull requests, …) |

## States

As data-model.md "Eval fixture states"; each state's setup list is asserted once by running
`python3 scripts/factory_status.py --json` in the target with the wrapper on PATH (the fixture fails if the
list differs from the table).
