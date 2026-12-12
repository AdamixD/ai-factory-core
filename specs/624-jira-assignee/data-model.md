# Data model: Jira assignee mirror (#624)

## People map (input; held by GitHub)

`JIRA_PEOPLE` = JSON object `{login: value}`, an Environment secret since #673 (spec 673: a variable was printed
in public logs).

| Field | Rule |
|---|---|
| login | a GitHub login; matched case-insensitively against an issue's assignees |
| value | an e-mail (contains `@`) or a Jira accountId (no `@`) |

Unset, blank or `{}` → the mirror is off. Malformed (a login twice in any case included) → configuration
error (R6).

## Register, part 1: `people` (new)

`people: {login (lower case): {"a": accountId, "f": fingerprint}}`

- written after a successful resolution; dropped when the login leaves the map, its fingerprint changes
  or Jira refuses a write with the account;
- never holds an e-mail.

## Register, ticket entry: `a` (new)

| Value | Meaning |
|---|---|
| absent | the mirror never ran for this Ref |
| `""` | the last computed assignee was nobody |
| accountId | the last computed assignee |

State transitions per run (map set, Ref with an issue):

| `a` | computed | write | new `a` |
|---|---|---|---|
| absent | nobody | none | `""` |
| absent | X | assign X (skipped when the ticket has X) | X |
| Y | Y | none (a manual change in Jira is kept) | Y |
| Y | X ≠ Y | assign X, or clear when X is nobody (skipped when the ticket already has it) | X |
| any | write refused | none | unchanged; the login's cache entry dropped; a warning |

## Desired (in memory): `assignees` (new)

The issue's assignee logins in GitHub's order; `None` for a row without an issue and an intake ticket (no
mirror).

## Ticket (in memory): `assignee` (new)

The ticket's current accountId or `None`, read with the search (`assignee` in `TICKET_FIELDS`).
