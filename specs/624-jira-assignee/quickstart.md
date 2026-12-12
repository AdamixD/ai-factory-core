# Quickstart: validate the Jira assignee mirror (#624)

## Tests (fake Jira, no network)

```bash
python3 -m unittest discover -s scripts/tests -p 'test_tracker_sync*.py'
python3 -m unittest scripts/tests/test_jira_openapi_pin.py
uv run generator/factory_sync.py --check
```

Expected: the people tests cover mapped, unmapped, hidden e-mail not found, two GitHub assignees, a manual
Jira change kept until GitHub changes, the first run that does not clear, a refused write, a malformed map,
bootstrap with and without the map; `violations == []` in every fake run; no report contains `@`.

## On core's Jira (the maintainer, after the merge)

1. Set the map (runbook, "People"; a secret since #673, spec 673), in the maintainer's own terminal:
   `gh secret set JIRA_PEOPLE --env jira --repo AdamixD/ai-factory-core` and paste the map at the prompt
2. Give the platform account "Assign issues" in the project if bootstrap says it is missing.
3. `gh workflow run tracker-sync.yml --ref develop -f mode=bootstrap` → the check `people` passes.
4. `gh workflow run tracker-sync.yml --ref develop -f mode=full -f dry-run=true` → lists `would assign …`.
5. Run without dry-run; assign and unassign an issue and watch its ticket follow.
