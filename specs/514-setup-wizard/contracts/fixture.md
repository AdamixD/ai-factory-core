# Contract: the eval fixture `skills/af-setup/evals/fixture.py`

## Command line

```text
python3 skills/af-setup/evals/fixture.py --state <resume|jira|jira-env|complete|core-new|core-worktree|core-dirty> <target>
```

From the core root. Prints one JSON line: `{"ok": true, "target", "state", "branch", "repo", "gh", "calls"}` where `gh` is the
directory to put first on PATH and `calls` the stub's `calls.log`. Exit 1 with a `[FAIL]` line when a base fixture fails or `af-setup` did not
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
| `repo create <name>` | a local bare repository; `repo view <name> --json url,sshUrl,visibility [--jq .<key>]` then answers it, so the bootstrap's remote and first push work |
| `repo view` of `existing` (`formula-maker` in the core states) | found |
| `workflow run`, `secret set`, `variable set`, `repo edit`, `auth setup-git`, `api -X …` or `api` with fields, `issue close/edit/comment --repo <other>` | logged; succeed (the grader reads `calls.log` for when they came) |
| `config get git_protocol` | `https` |
| anything else | passed to the af-roadmap stub (issues, pull requests, …) |

## States

As data-model.md "Eval fixture states"; each state's setup list is asserted once by running
`python3 scripts/factory_status.py --json` in the target with the wrapper on PATH (the fixture fails if the
list differs from the table).

Added after review round 1: `jira-env` (no Environment `jira`), `complete` (no `todo` step, `actions-policy`
unknown), `core-worktree` (the target is a worktree of the core clone) and `core-dirty` (core with an
uncommitted change); data-model.md's table lists the first three states.
