# Quickstart: validate #673

1. The regression tests (red before the fix, green after):

   ```bash
   python3 -m unittest scripts/tests/test_tracker_sync_workflow.py scripts/tests/test_tracker_sync_people.py
   ```

   - the workflow test: job `jira` passes `secrets.JIRA_PEOPLE` and `JIRA_PEOPLE_VARIABLE`, and no workflow passes
     `vars.JIRA_PEOPLE` by value (contract `contracts/people-secret.md`);
   - the people tests: the leftover warning in `bootstrap`, `project` and `full`; the masks in GitHub Actions only;
     the logins in `bootstrap`'s fact; no value in any output.

2. Core's copy equals its source: `uv run generator/factory_sync.py --check`.

3. The whole suite and the repository checks (AGENTS.md, "Checks").

4. After the merge, in core (the maintainer, not this session; runbook `docs/runbooks/jira-overlay.md`, "People"):
   set the secret in their own terminal with `gh secret set JIRA_PEOPLE --env jira`, run `bootstrap`, and check
   that its log shows `JIRA_PEOPLE: ***`, `JIRA_PEOPLE_VARIABLE: false` and the mapped logins, and no value.
