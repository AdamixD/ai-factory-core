# Contract: the people map as a secret (#673)

Changes the input of `specs/624-jira-assignee/contracts/jira-people.md`; everything else there holds.

## Workflow → bot (job `jira`, step "tracker-sync")

| Bot env | Workflow expression | Printed in the step header |
|---|---|---|
| `JIRA_PEOPLE` | `${{ secrets.JIRA_PEOPLE }}` | `***` |
| `JIRA_PEOPLE_VARIABLE` | `${{ vars.JIRA_PEOPLE != '' }}` | `true` or `false` |

No workflow of core or of the managed set passes `vars.JIRA_PEOPLE` by value.

## Bot output

- GitHub Actions only (`GITHUB_ACTIONS=true`), valid map: one line `::add-mask::<value>` per value on stderr,
  before any other output.
- `JIRA_PEOPLE_VARIABLE=true`: the leftover warning of `data-model.md` – `bootstrap`: in the check `people`'s
  warnings; `project`, `full`: in the report's warnings. Exit codes unchanged.
- `bootstrap` fact of the check `people`: `N people mapped (<login>, …), each one assignable account in
  <project>` (logins in lower case, sorted).
- Never an e-mail or accountId in a report, summary, annotation or register.
