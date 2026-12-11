# Research: A tracker-sync push run only relays (#619)

## D1 – Fix the workflow, not the merge train's rule

- **Decision**: no run the merge train counts (`push`, `pull_request`) joins the concurrency group `tracker-sync`;
  `scripts/merge-pr.sh` (`CHECK_RUNS_JQ`, spec 227) stays as it is.
- **Rationale**: GitHub keeps at most one pending run per concurrency group and cancels the older pending one when a
  new run arrives ("Using concurrency", GitHub Docs). With `cancel-in-progress: false` this cannot be configured
  away, so as long as a push run's job waits in the group, any burst of three events (push, `issues: closed`, the
  relay's dispatch – the normal result of a train merge) may cancel it. Taking push runs out of the group removes
  the cause in core and, through product sync, in every product. A cancelled `issues`, `schedule` or
  `workflow_dispatch` run is already ignored by the train (spec 227; dispatch counts only on a commit without any
  push run, spec 327).
- **Alternatives considered**: (a) the train ignores a cancelled check run when a newer run of the same workflow on
  the same commit completed – generic, but it loosens the base gate for every workflow and needs the superseding
  run to be on the same commit; (b) both – more code, same effect for #619. Rejected in grilling.
- **Side effect**: a Jira outage or a run with an alarm (ADR-0081: such a run fails) no longer reddens the push
  run of `develop` or `main`, so Jira can no longer stop the train at all (FR-49: CI and the merge train never call
  Jira).

## D2 – One relay job for both events

- **Decision**: job `relay` runs on `push` and on a repository pull request's event; its checkout is the pushed
  commit for a push and `develop` for a pull request; its dispatch targets the pushed branch (`github.ref_name`,
  `develop` or `main`) for a push and `develop` for a pull request. Both values come from expressions in `env` /
  `with:`, never in the shell text.
- **Rationale**: the relay's guarantees (no secret, no Environment, `contents: read` + `actions: write`, a
  checkout without credentials, the overlay read from reviewed code) are the same; one job keeps one place to test
  them. A push's commit on `develop` or `main` is reviewed code, so reading its profile is safe and correct for a
  push to `main` (its own profile).
- **Alternatives considered**: a second job `push-relay` – duplicates the step and the tests; keep job `jira` on
  push with its own group (`tracker-sync-push`) – would run Jira writes in parallel with the bot, breaking the one
  writer (ADR-0078).

## D3 – Job `profile` runs only where job `jira` may run

- **Decision**: `profile` and `jira` run only on `issues`, `schedule` and `workflow_dispatch`
  (`if: github.event_name != 'push' && github.event_name != 'pull_request'`); the mode step's `case` drops `push`, so a
  push reaching it would fail loudly (`unexpected event push`).
- **Rationale**: a push run then holds exactly one job, the relay; nothing in it depends on Jira or waits on the
  group.

## D4 – Dispatch retries

- **Decision**: three attempts, 10 s apart (two pauses, at most ~20 s), then `::error` and exit 1; each failed
  attempt before the last writes a `::warning`. The pause is the external `sleep`, so a test stubs it in `PATH`.
- **Rationale**: the maintainer's choice; a lasting failure stays visible (a red relay), `gh run rerun` fixes it,
  and the hourly `full` catches Jira up in the meantime.

## D5 – The router reads the newest bot run

- **Decision**: `tracker_read.read_report` (no run id) lists the 20 newest completed runs of `tracker-sync.yml`
  (`gh run list --status completed --limit 20`), keeps those whose `event` is `issues`, `schedule` or
  `workflow_dispatch` and whose `conclusion` is not `cancelled`, and reads the first one's report. None among them →
  reason "no finished tracker-sync run of the bot (issues, schedule or workflow_dispatch, not cancelled) among the
  latest 20"; alarms and warnings stay unknown.
- **Rationale**: relay runs (push, pull request) and cancelled pending runs carry no report; a run whose job
  `jira` failed (an alarm) carries one and must be read. 20 covers a burst of relays and cancels: every train merge
  adds at most a push relay, a pull-request relay and one cancelled run, and the hourly `full` and every issue event
  are bot runs. `gh run list --event` takes one event only, so the filter is local.
- **Alternatives considered**: three `--event` calls and a merge by date – three calls for the same answer;
  checking artifacts per run – a download per candidate.

## D6 – The record

- **Decision**: ADR-0110 (`proposed`), refining ADR-0078 and ADR-0109; ADR-0109's own text is not rewritten
  (constitution VII). No requirement change: FR-49 ("one workflow with one `concurrency` group") and FR-65 ("one
  run at a time"; the projection on issue and pull-request events) still hold, and the projection after a push now
  starts through a dispatch.

## Observation (out of scope)

The managed `dashboard.yml` has job `pages` in group `dashboard-pages` (`cancel-in-progress: false`) on a push to
`develop` and on a dispatch; a burst of three such runs could cancel a push run's pending `Dashboard on Pages`.
Pushes to `develop` come one at a time through the train, so it needs a hand dispatch at the same moment; recorded
in the pull request as an observation, not fixed here (grilling).
