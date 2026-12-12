---
status: accepted
date: 2026-12-12
decision-date: 2026-12-12
deciders: Adam Dąbkowski
supersedes:
superseded-by:
refines: ADR-0114
---
# ADR-0118 The people map is an Environment secret, and a leftover variable is only reported

## Context and Problem Statement
ADR-0114 keeps the people map `JIRA_PEOPLE` (GitHub login → organisational e-mail or Jira accountId) in
the Environment `jira`, and spec 624 (research R8) made it a variable: e-mails are not credentials, and a
variable can be read back. The managed workflow passed it as `JIRA_PEOPLE: ${{ vars.JIRA_PEOPLE }}` in the
bot step's `env:`. GitHub prints a step's evaluated environment in the step header of the log and masks only
secrets. In ai-factory-core, a public repository, the two runs of the live test on 2026-12-12 (`bootstrap`
and a `full` dry-run) printed the whole map with its e-mails for anyone to read (Bug #673); the variable and
both logs were deleted the same day. ADR-0114's first driver – no personal data in a log – was broken by the
workflow, not by the bot, which never prints a value. Where does the map live so that no run prints it, and
what happens to repositories that already set the variable?

## Decision Drivers
- No personal data in the repository, a log, a report or the register (ADR-0114, GR-SEC-004).
- Public repositories: core is public, and products may be.
- A repository that followed the old runbook must notice, not silently lose the mirror.
- The maintainer must still be able to check what the map holds.

## Considered Options
1. An Environment secret `JIRA_PEOPLE`, no fallback to the variable; the workflow passes only whether a
   variable exists, and the bot warns while one does; each value is registered as a log mask.
2. A secret with a fallback to the variable (`secrets.JIRA_PEOPLE || vars.JIRA_PEOPLE`).
3. Keep the variable but hand it to the bot outside `env:` (a file, `$GITHUB_ENV`).
4. A map of accountIds only, kept as a variable.

## Decision Outcome
Chosen option: "1", because GitHub masks only secrets and any reference to the variable's value prints it.

- The job `jira` passes `JIRA_PEOPLE: ${{ secrets.JIRA_PEOPLE }}`; no managed or core workflow passes
  `vars.JIRA_PEOPLE` by value.
- It passes `JIRA_PEOPLE_VARIABLE: ${{ vars.JIRA_PEOPLE != '' }}` (`true` or `false`). On `true` every mode
  warns that the variable is ignored and unsafe and how to move the map (in `bootstrap` on the check
  "People"); a warning never blocks a run.
- In GitHub Actions the bot writes `::add-mask::` for each value of a valid map before any other output,
  because GitHub masks a JSON secret only whole, never a part of it.
- A secret cannot be read back: `bootstrap`'s check "People" names the mapped logins (public GitHub
  logins, never a value). Everything else of ADR-0114 holds.

### Consequences
- Good: no run prints the map; a value printed by mistake is masked too.
- Good: a repository with the old variable gets a warning on every run until it moves.
- Bad: the maintainer cannot read the map back from GitHub and keeps its source elsewhere.
- Bad: the mirror stops in a product with the variable between its sync and the move to the secret.

### Confirmation
`scripts/tests/test_tracker_sync_workflow.py` checks that job `jira` passes the secret and the presence
flag and that no workflow passes `vars.JIRA_PEOPLE` by value; `scripts/tests/test_tracker_sync_people.py`
checks the warning in every mode, the masks only in GitHub Actions and the logins in `bootstrap`'s fact.

## Pros and Cons of the Options

### 1. A secret, presence only for the variable
- Good: masked by GitHub; the leftover is visible without reading it.
- Bad: not readable back; one more `env` entry.

### 2. A fallback to the variable
- Good: nothing stops for a repository that has not moved.
- Bad: prints the map whenever the secret is unset – the leak stays for exactly those repositories.

### 3. The variable outside `env:`
- Good: readable back.
- Bad: the value is still unmasked in GitHub's settings and in any later step that echoes it; fragile.

### 4. AccountIds only, as a variable
- Good: no e-mail.
- Bad: still publishes which GitHub login is which Jira account, and drops the organisational e-mail that
  ADR-0114 chose as the identity.

## More Information
- Refines ADR-0114 (the map's storage and what the workflow passes); FR-65 changes through CR-032.
- Related: Bug #673, spec `specs/673-people-map-secret/`, spec 624 research R8, runbook
  `docs/runbooks/jira-overlay.md` ("People"), GitHub's guide "Using secrets in GitHub Actions".
