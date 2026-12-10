# Contract: `setup` in the state document, schema 3

`python3 scripts/factory_status.py --json` prints `"schema": 3` and a key `setup`: a list of seven objects in
this order (data-model.md). Example, a product online:

```json
"setup": [
  {"actor": "human", "check": "gh api graphql: the owner's issue types hold Task, Bug, User Story and Epic", "id": "issue-types", "reason": null, "runbook": "docs/runbooks/issue-types.md#1-check", "state": "done"},
  {"actor": "agent", "check": "core's .github/sync-products.json on develop lists this repository", "id": "sync-list", "reason": null, "runbook": "docs/runbooks/sync-app.md#4-add-a-product", "state": "done"},
  {"actor": "human", "check": "core's newest Product sync run with a job Sync <repository>: that job succeeded", "id": "sync-app", "reason": null, "runbook": "docs/runbooks/sync-app.md#4-add-a-product", "state": "done"},
  {"actor": "human", "check": "a workflow runs on pull_request_target: an active Actions policy allows that event", "id": "actions-policy", "reason": null, "runbook": "docs/runbooks/product-sync.md#core-sync-on-a-public-repository", "state": "done"},
  {"actor": "human", "check": "an active ruleset covers main and develop", "id": "rulesets", "reason": "no active ruleset covers main and develop; checked once T-67 (#467) lands", "runbook": "docs/adr/ADR-0089-….md", "state": "n/a"},
  {"actor": "human", "check": "with external-tracker: jira, the Environment jira with branch policies develop and main and its secret JIRA_TOKEN", "id": "jira", "reason": "the Jira overlay is off (external-tracker: none)", "runbook": "docs/runbooks/jira-overlay.md#3-the-profile-and-the-environment", "state": "n/a"},
  {"actor": "human", "check": "with the copilot agent, the VS Code approvals mode and allowlist in user settings", "id": "vscode", "reason": "checked once T-66 (#466) lands: VS Code user settings are in neither the repository nor GitHub", "runbook": "docs/adr/ADR-0091-….md", "state": "n/a"}
]
```

Offline, every step that needs GitHub is `"state": null, "reason": "GitHub was not read: offline"`; steps
decided by the profile or the repository keep their `n/a`.

Stable for T-66 and T-67: the ids, their order and actors; those items change the check, the runbook and the
`PENDING` reason only.

Readers: the router (`af-factory`, gate `setup-incomplete`), the wizard `af-setup` (US-49: resumes at the first
`todo`), the dashboard (`status`, validated by `dashboard/dashboard.schema.json`).
