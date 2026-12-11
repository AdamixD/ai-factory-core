# Contract: the setup step `pages`

`python3 scripts/factory_status.py --json`, key `setup` (schema 3, unchanged): one more entry after
`rulesets`, before `jira`:

```json
{"actor": "agent", "check": "Pages builds from GitHub Actions and the environment github-pages lets develop deploy (public repositories)", "id": "pages", "reason": "Pages is off", "runbook": "docs/runbooks/product-sync.md#the-dashboard-on-pages", "state": "todo"}
```

States and reasons: [data-model.md](../data-model.md). The `--brief` line and the gate
`setup-incomplete` name it like every step.

GitHub calls (only when no local decision applies), after the repository call the list already makes
(`gh repo view --json nameWithOwner,defaultBranchRef,visibility`):

1. `gh api repos/<repo>/pages`
2. `gh api repos/<repo>/environments/github-pages`
3. `gh api repos/<repo>/environments/github-pages/deployment-branch-policies` – only with custom
   branch policies.

The wizard (`skills/af-setup/references/steps.md`): actor agent; one action `gh api --method POST
repos/<owner>/<repo>/pages -f build_type=workflow` (`--method PUT` with the same field when a site
built from a branch exists; an environment that forbids `develop`: link Settings → Environments →
github-pages, add `develop`); needs the yes of the person in the session that runs it (ADR-0100);
check: the list read again.
