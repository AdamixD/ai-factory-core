---
status: accepted
date: 2026-12-12
decision-date: 2026-12-12
deciders: Adam Dąbkowski
supersedes:
superseded-by:
refines: ADR-0062, ADR-0078
---
# ADR-0116 The dashboard reads the Jira keys from the bot's report, never from Jira

## Context and Problem Statement
With `external-tracker: jira` the maintainer talks with a Jira-side colleague about tickets, while the
dashboard (ADR-0062) names items, epics and issues only by their roadmap IDs and issue numbers (#621).
The map from a Ref (ADR-0079) to its Jira key lives in the bot's register, in Jira user properties that
only the bot's platform account reads (ADR-0078); CI and the dashboard make no call to Jira (FR-49), and
the bot's report artifact `tracker-sync-report` carried no map. How does the dashboard learn each item's
Jira key?

## Decision Drivers
- No Jira credentials or calls outside the bot (FR-49, ADR-0078).
- Products without Jira pay nothing (FR-49).
- An unreadable map is said, never shown as "no keys" (FR-60).
- One product sync delivers it; no workflow change.

## Considered Options
1. The bot's report carries the register's map; the dashboard build reads the newest bot report.
2. The dashboard build reads Jira with a read token (as `tracker_read.py` does for intake).
3. The bot writes the map into the repository (a committed file or an issue comment).

## Decision Outcome
Chosen option: "1", because it keeps the bot the only reader and writer of Jira and reuses the report
the agent side already reads (FR-57, ADR-0110).

- `tracker_sync.py` adds `tickets` (Ref → `{key, state}`, the whole register after the run, entries with
  a key only) to its JSON report of modes `project` and `full`; `bootstrap` and error reports have none.
- `factory_dashboard.py` reads the report of the newest finished bot run that was not cancelled
  (`tracker_read.read_report`, ADR-0110) and writes `tracker` into `dashboard.json` (schema 2, additive):
  `null` without the overlay, reading nothing; else the profile's site and project, the keys of this
  repository by the dashboard's labels (`T-96`, `#619`), `available`, `reason` and the run read. The local
  mode reads it at most every 10 minutes.
- The pages show the key after each item and epic ID as a muted link to `<site>/browse/<KEY>`, and one
  line "Jira keys: <reason>" when the map is unavailable.

### Consequences
- Good: no new credential, no Jira call from CI, the build or the page; products without Jira read
  nothing.
- Good: the keys are as fresh as the bot's last run (every issue event and the daily schedule).
- Bad: a key appears only after a bot run with this change, and disappears while the newest bot run's
  artifact is missing or expired; the page then says why.
- Bad: the report artifact grows with the register (a few hundred entries).

### Confirmation
Tests: `scripts/tests/test_tracker_sync_projection.py` (the report's `tickets`),
`scripts/tests/test_tracker_read.py`, `scripts/tests/test_factory_dashboard.py` (`tracker`, no `gh run`
call without the overlay); the contract check against `dashboard/dashboard.schema.json`; the app's unit
and end-to-end tests. Review axis `contract` checks that no Jira call is added outside the bot.

## Pros and Cons of the Options

### 1. The bot's report carries the map
- Good: one reader and writer of Jira; the selection of the bot's run already exists (#619).
- Bad: freshness and availability follow the bot's runs and GitHub's artifact retention.

### 2. The dashboard build reads Jira
- Good: always fresh.
- Bad: a Jira token in the dashboard's snapshot job and on every maintainer's machine, against FR-49 and
  ADR-0078; a Jira outage slows every build.

### 3. The bot writes the map into the repository
- Good: no artifact retention; readable offline.
- Bad: the bot would write to the repository, outside its mirror role (ADR-0078), and every run would
  produce a commit or a comment.

## More Information
- Related: FR-33, FR-37, FR-49, FR-57, ADR-0062, ADR-0078, ADR-0079, ADR-0110; roadmap T-96, spec 621.
- Refines ADR-0062 (a `tracker` part of the contract) and ADR-0078 (the report carries the register's map).
