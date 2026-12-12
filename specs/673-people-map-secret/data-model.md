# Data model: tracker-sync keeps the people map out of public Actions logs (#673)

## People map (changed storage)

- Format and validation: unchanged (spec 624 `data-model.md`): JSON object, GitHub login → e-mail or accountId.
- Storage: the **secret** `JIRA_PEOPLE` of the Environment `jira`. Write-only for people: set whole with
  `gh secret set JIRA_PEOPLE --env jira`; never read back.
- In a run: the bot's environment variable `JIRA_PEOPLE`; each value becomes a log mask in GitHub Actions.

## Presence flag (new)

- `JIRA_PEOPLE_VARIABLE`: `true` while a variable `JIRA_PEOPLE` is non-empty at any level GitHub resolves
  (Environment, repository, organisation); `false` or unset otherwise. Any other value counts as `false`.

## Leftover warning (new)

- Text: `a variable JIRA_PEOPLE exists: the bot ignores it, and a variable is printed in the log of every run that
  reads it; move the map to the secret JIRA_PEOPLE and delete the variable (<runbook>)`.
- Where: `bootstrap` – the warnings of the check `people`; `project`, `full` – the report's warnings.
- Never blocks: exit codes unchanged.
