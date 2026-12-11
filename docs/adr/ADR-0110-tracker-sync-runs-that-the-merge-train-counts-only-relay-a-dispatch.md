---
status: accepted
date: 2026-12-11
decision-date: 2026-12-11
deciders: Adam Dąbkowski
supersedes:
superseded-by:
refines: ADR-0078, ADR-0109
---
# ADR-0110 tracker-sync runs that the merge train counts only relay a dispatch

## Context and Problem Statement
Since US-54 (#605, ADR-0109) the managed workflow `tracker-sync` runs its job `Jira` on `push`, `issues` and
`workflow_dispatch` events, and only that job is in the concurrency group `tracker-sync`
(`cancel-in-progress: false`; spec 593, research D4). GitHub keeps at most one pending run per group and cancels
the older pending one when a newer run arrives. A merge-train merge that closes an issue makes three runs at once:
the squash push, the `issues: closed` event and the dispatch of the pull-request relay. On 2026-12-11, after #618,
the push run on `7d20292` (run 48774730773) was the cancelled one. The merge train (`scripts/merge-pr.sh`, spec
227) counts `push`, `pull_request` and `pull_request_target` runs, so it reported `develop` "not green" and stopped
until someone reran the run (Bug #619). After #616 the `issues` run was the cancelled one and nothing stopped: it is
a race. The workflow is a managed product file, so every product's train inherits it. A push run that waits for
Jira also lets a Jira outage or alarm (ADR-0081: such a run fails) redden `develop`. Which runs of `tracker-sync`
may hold the Jira job, so that the merge train never depends on it?

## Decision Drivers
- The merge train stops only on a real failure of the base (GR-GIT-005); it never calls Jira (FR-49, ADR-0078).
- One writer to Jira at a time (ADR-0078) and a projection after every push to `develop` or `main` (FR-49).
- The Jira token reaches only the reviewed code of `develop` and `main` (ADR-0109).
- One rule for core and products (managed files); the base gate of the train stays strict for every workflow.

## Considered Options
1. Runs the train counts only relay: a `push` run, like a `pull_request` run, dispatches the workflow; job `Jira`
   runs on `issues`, `schedule` and `workflow_dispatch` only.
2. The train ignores a cancelled check run that a newer run of the same workflow on the same commit superseded.
3. Both.

## Decision Outcome
Chosen option: "1", because it removes the cause – no run the train counts ever waits in the group – without
loosening the train's base gate for any other workflow.

- **Push.** On a push to `develop` or `main` the workflow runs only job `Relay`: no secret, no Environment,
  `contents: read` and `actions: write`, a checkout of the pushed commit without credentials; with
  `external-tracker: jira` in that commit's profile it dispatches mode `project` on the pushed branch, every time,
  also when the merge's pull-request relay dispatches too (a merged pull request from a fork or Dependabot has no
  relay). Jobs `Profile` and `Jira` do not run on `push` or `pull_request`.
- **Pull request.** The relay of ADR-0109 is unchanged (it checks out `develop` and dispatches on `develop`;
  forks and Dependabot are skipped), apart from the retries below.
- **Retries.** A relay tries its dispatch three times, 10 seconds apart, then fails visibly; the hourly `full`
  catches Jira up meanwhile.
- **One writer.** Job `Jira` alone stays in the group `tracker-sync` with `cancel-in-progress: false`; a cancelled
  pending bot run is replaced by a newer one that projects the state as it is then (ADR-0078). The merge train
  ignores `issues`, `schedule` and `workflow_dispatch` runs on a commit with push runs (spec 227, spec 327).
- **Reading the report.** The router reads the alarms of the newest finished `issues`, `schedule` or
  `workflow_dispatch` run that was not cancelled (`scripts/tracker_read.py`), since relay and cancelled runs carry
  no report.
- **Products** get it with product sync (the workflow and `tracker_read.py` are managed). Not breaking: a product
  does nothing.

### Consequences
- Good: a cancelled `tracker-sync` run never stops the merge train, in core or in a product; no manual rerun.
- Good: a Jira outage or alarm never reddens the push run of `develop` or `main`; the router still shows the alarms.
- Good: `scripts/merge-pr.sh` keeps its strict rule: a cancelled push or pull-request check is not green.
- Bad: a push costs two runs (the relay and the projection), and the projection starts seconds later.
- Bad: a merge into `develop` dispatches twice (push and pull-request relays); the group collapses them.
- Bad: a lasting dispatch failure (three attempts) still reddens the push run; it is a GitHub failure, fixed by a
  rerun.

### Confirmation
- The workflow tests (`scripts/tests/test_tracker_sync_workflow.py`): on `push` only job `Relay` runs; one
  `concurrency:` (job `Jira`); the relay dispatches on the pushed branch and retries three times.
- The reader tests (`scripts/tests/test_tracker_read.py`): relay and cancelled runs are skipped.
- In core: after the merge, the next train merge that closes an issue goes on without a rerun.

## Pros and Cons of the Options

### 1. Runs the train counts only relay
- Good: the cause is gone; the train's rule is untouched; Jira cannot redden the base at all.
- Bad: one more run per push.

### 2. The train ignores a superseded cancelled run
- Good: generic, also for other workflows with a concurrency group.
- Bad: loosens the base gate for every workflow; covers only a superseding run on the same commit; Jira can still
  redden the push run.

### 3. Both
- Good: two lines of defence.
- Bad: the loosened gate of option 2 for no gain over option 1 in #619.

## More Information
- Refines ADR-0078 (the workflow's events and modes) and ADR-0109 ("Triggers": a push now relays like a pull
  request).
- Related: FR-49, FR-57 (its "latest finished `tracker-sync` run" is the latest run of the bot), FR-65, GR-GIT-005,
  spec 227, spec 593, spec 619, Bug #619.
- The same class of race in the managed `dashboard.yml` (group `dashboard-pages`) is an observation of spec 619,
  not decided here.
