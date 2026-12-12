# Contract: the people map and what the bot says about it (#624)

## Input

The job `jira` of `tracker-sync.yml` passes the Environment secret `JIRA_PEOPLE` to
`scripts/tracker_sync.py` as the environment variable of the same name (a variable until #673; spec 673,
`specs/673-people-map-secret/contracts/people-secret.md`, which also changes the `bootstrap` fact below).

```json
{"alice": "<organisational e-mail>", "bob": "<Jira accountId>"}
```

## Exit codes (unchanged meaning)

- 2 – `JIRA_PEOPLE` is malformed in mode `project` or `full` (before any Jira call); the message names the
  login or says the variable is not a JSON object.
- 1 – `bootstrap` with a gap of the people check, as for any gap; never because of a warning.

## Jira calls (new; all in `OPERATIONS` and the pinned extract)

| Name | Method and path | Kind |
|---|---|---|
| `user_search` | `GET /rest/api/3/user/search` (`query`, `maxResults`) | read |
| `assignable_search` | `GET /rest/api/3/user/assignable/search` (`project`, `accountId`) | read |
| `assign_issue` | `PUT /rest/api/3/issue/{issueIdOrKey}/assignee` | write |

`assignee` joins the fields of the ticket search and of `GET /issue`.

## Report

- `bootstrap`: a check `people` – the fact `N people mapped, each one assignable account in <project>`, or
  one gap per login: `<login>: no Jira account found for its map value (…)`, `<login>: more than one Jira
  account matches its map value (…)`, `<login>: its Jira account cannot be assigned issues in <project> (…)`;
  a malformed map is one gap with the configuration error's text. `ASSIGN_ISSUES` joins the required
  permissions when the map is set, and `USER_PICKER` (Browse users and groups) when it holds an e-mail.
- `project`, `full`: a fact `people: N mapped in JIRA_PEOPLE, M resolved from Jira this run`; actions
  `assigned <KEY> to <login>`, `unassigned <KEY>`, `would assign <KEY> to <login>` or `would unassign <KEY>`
  in a dry run; one warning per unmapped login (`<login> is assigned on GitHub but not in JIRA_PEOPLE: it
  gives no ticket an assignee (…)`) and per unresolved login (`<login> (JIRA_PEOPLE): <problem>; it gives no
  ticket an assignee (…)`); a refused write: `<Ref>: Jira refused to assign <KEY> to <login> (…); the next
  run tries again`.
- Never an e-mail, never a token.
