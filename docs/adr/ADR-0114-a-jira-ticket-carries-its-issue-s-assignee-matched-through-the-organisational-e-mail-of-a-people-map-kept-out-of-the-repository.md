---
status: accepted
date: 2026-12-11
decision-date: 2026-12-11
deciders: Adam Dąbkowski
supersedes:
superseded-by:
refines: ADR-0078, ADR-0081, ADR-0109
---
# ADR-0114 A Jira ticket carries its issue's assignee, matched through the organisational e-mail of a people map kept out of the repository

## Context and Problem Statement
Since ADR-0109 an assignee on GitHub is a claim: it moves the ticket to In Progress, but
`tracker-sync` writes no assignee in Jira (`scripts/tracker_sync.py`: creation sends project, type,
summary, labels and description; `TICKET_FIELDS` had no assignee). Run 48782448242 moved AF-195
(#619) to In Progress with nobody on it while #619 was assigned (#624). To show who works on a
ticket, the bot must turn a GitHub login into a Jira account. GitHub exposes no e-mail of an
account, and Jira hides most users' e-mails from searches, so nothing in either API links the two.
The maintainer's decision of 2026-12-11: the identity is the organisational account – one
organisational e-mail holds the organisation's subscription (the Copilot seat) and is the Jira
login. How does the bot match a GitHub login to a Jira account, and who owns the field?

## Decision Drivers
- No personal data in the repository, a log, a report or the register (GR-SEC-004).
- GitHub stays the source (ADR-0078); no tug of war with a person in Jira (ADR-0081).
- Not breaking for products (ADR-0074): without configuration, nothing changes.
- Works where Jira hides e-mails.

## Considered Options
1. A people map in the Environment `jira` (`JIRA_PEOPLE`, GitHub login → organisational e-mail or Jira
   accountId), resolved by the bot and cached as accountIds; GitHub owns the field, written only when
   the computed assignee changes.
2. The same map in the repository (`.factory/people.yaml`).
3. Match by name: the GitHub profile's name against Jira's display names.
4. As 1, but the bot restores the assignee on every `full` run like a state (with the fuse).

## Decision Outcome
Chosen option: "1", because it keeps personal data out of the repository, matches an identity the
organisation already manages, and never fights a person's change in Jira.

- The variable `JIRA_PEOPLE` of the Environment `jira` holds a JSON object: GitHub login (any case) →
  e-mail (a value with `@`) or Jira accountId. Unset or blank, the mirror is off: no assignee write and
  no `ASSIGN_ISSUES` required. A malformed map stops `project` and `full` before any Jira call and is a
  gap of `bootstrap`; messages name logins, never values.
- An e-mail resolves to exactly one active, assignable account in the project; an accountId (the way
  out when Jira hides the e-mail) is only checked to be assignable. The register keeps the accountId
  and a short fingerprint of the map value, never the value; a changed value or a refused write makes
  the bot resolve again.
- A ticket's assignee is the account of the first assignee login, in GitHub's order, that is mapped and
  resolved; nobody otherwise. Every Ref with an issue counts, Done included; an intake ticket's assignee
  stays the intake claim (ADR-0080).
- The bot writes the assignee only when the computed one differs from the last one it computed for the
  Ref; the first run with the map sets people and never clears. A person's change in Jira stays until
  GitHub (or the map) changes. Unmapped and unresolved logins are warnings, never alarms.
- `bootstrap` requires `ASSIGN_ISSUES` with the map and resolves every person live.

### Consequences
- Good: Jira shows who works on a ticket without a second assignment; core and products get it from
  one managed workflow and script.
- Good: the map lives with the token in the Environment, edited with one `gh variable set`.
- Bad: a person's mapping is a manual step per repository (runbook `jira-overlay.md`, "People").
- Bad: a manual assignee in Jira can disagree with GitHub until GitHub changes; the claim's state
  (ADR-0109) still follows GitHub only.
- Bad: an unresolved login costs two Jira reads on every run until the map is fixed.

### Confirmation
`scripts/tests/test_tracker_sync_people.py` against the fake Jira (pinned OpenAPI extract): mapped,
unmapped, hidden e-mail, two assignees, a manual change kept until GitHub changes, the first run that
does not clear, a refused write, a malformed map, `bootstrap` with and without the map, and no `@` in
any report or register value. The workflow test checks that `JIRA_PEOPLE` reaches the bot.

## Pros and Cons of the Options

### 1. A people map in the Environment, written on change
- Good: no personal data in the repository; an accountId covers hidden e-mails.
- Good: no tug of war; few writes.
- Bad: a manual step per person and repository; a Jira-side change is not corrected.

### 2. The map in the repository
- Good: reviewed and versioned with the code.
- Bad: e-mails in a repository's history forever (GR-SEC-001's spirit, GR-SEC-004); products would
  publish their people.

### 3. Match by name
- Good: no configuration.
- Bad: names are neither unique nor stable; a wrong match assigns work to a stranger.

### 4. Restore on every `full` run
- Good: Jira always equals GitHub.
- Bad: a person reassigning in Jira is undone within an hour, then fused – the tug of war ADR-0081
  avoids for the assignee, which is a person's field more than a state is.

## More Information
- Refines ADR-0078 (the bot as the one writer: a new field and the people map in its Environment),
  ADR-0081 (the assignee is written on change, not corrected) and ADR-0109 (the claim's assignee is
  now also the ticket's).
- Related: FR-49, FR-65 (CR-029), ADR-0080, issue #624, spec `specs/624-jira-assignee/`, roadmap US-57.
