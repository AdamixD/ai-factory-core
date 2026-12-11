---
status: accepted
date: 2026-12-10
decision-date: 2026-12-10
deciders: Adam Dąbkowski
supersedes:
superseded-by:
refines: ADR-0062
---
# ADR-0097 Delivery metrics are computed by the dashboard contract from git, GitHub and the review and execution records

## Context and Problem Statement
FR-37 (CR-007) asks the dashboard to show the execution card of a roadmap item or a pull request – the times
from the issue to the first commit, the pull request and the merge, the review rounds with their verdicts and
P0–P3 findings, the failed CI runs before the merge, the size, the tasks, and the Spec Kit step durations and
agent usage from the execution record (FR-38, ADR-0096) or "no data" – and, for a window (since the latest
release, 30 or 90 days), the merge and release frequency, the median lead time from pull request to merge, the
change failure rate as an approximation, the median time from a Bug to the merge of its fix, the first-round
review pass rate, the mean number of review rounds, the P0 and P1 findings per pull request and the open
deferred findings, every median with its sample size.

The dashboard reads one versioned document, `dashboard.json` (ADR-0062), written by a standard-library
script; its live overlay on Pages (ADR-0084) only replaces the open pull requests. The merge train squashes,
so a branch's commits are gone from `develop`; GitHub alone knows when a pull request opened, its first
commit and its CI runs. Where are the metrics computed, from which sources, and how are they defined?

## Decision Drivers
- One definition of each metric, tested once, the same for every reader of the document.
- The local mode and a snapshot without GitHub still show what git and the files can show (FR-22).
- A missing value is never shown as zero; every rate and median says how many cases it rests on.
- The snapshot stays inside GitHub's limits with the workflow's own token, without a call per pull request.
- The execution record is read by its own rules, never trusted by shape.

## Considered Options
1. The contract script computes fact records and the windows into a new required part `delivery`
   (schema 2); the application renders.
2. The script writes fact records only; the application computes the windows.
3. A separate metrics document and script beside `dashboard.json`.

## Decision Outcome
Chosen option: "1", because it keeps one implementation of the definitions in the script that already reads
every source, deterministic from `generated.at`. Decided on 2026-12-10 in the feature grilling of #237
(US-19), answered by the coordinating session as the maintainer's proxy; awaiting the maintainer's
acceptance.

1. **Contract.** `dashboard.json` schema 2 = schema 1 plus the required key `delivery` (spec 237
   `data-model.md`): `sources` (the pull requests, issues and runs read from GitHub, each with its
   availability and reason), one fact record per open or merged pull request into the integration branch,
   and the windows `release`, `30` and `90`. The application reads schema 2 only.
2. **Sources.** git: the merges with their date, type, issue and size (the squash commit's subject and
   numstat) and the `Usage:` and lean `Review:` lines of the squash body (the merge train writes the
   description there); the files: `review.md` rounds, `tasks.md`, `usage.json`; GitHub: one GraphQL query for
   the newest 300 pull requests (opening, merge, first commit, head branch, size of the open ones), all issues
   (opening time, type) and three lists of failed workflow runs. The snapshot job reads runs with
   `actions: read`; the local mode reads these at most every 10 minutes.
3. **Execution record.** `specs/<dir>/usage.json` counts only when `execution_record.problems()` finds no
   problem; a `Usage:` line counts when it matches spec 238's contract and is not `Usage: unknown (…)`;
   anything else is "no data" with the reason. Tokens are the four token fields of the attributed `all`
   totals, requests apart, unattributed work apart; a step lasts from its start to the next known start, the
   last one to the merge; the card names the measured head.
4. **Windows.** (start, `generated.at`], start = the latest `v*` tag's date or 30 / 90 days back. Merges and
   releases are counted; lead time is the median from opening to merge; the change failure rate is the Bugs
   opened over the `feat` merges in the window, labelled an approximation, both counts shown; time to restore
   is the median from a Bug's opening to the first `fix` or `hotfix` merge naming it. A median of an even
   sample is the floor of the mean of the two middle values; a median without a sample is `null` with
   `n = 0`.
5. **AI review metrics.** Over the window's merges with a review: first-round pass from round 1 of
   `review.md` or a lean line naming round 1 with a passing verdict (a passing round ends a review,
   ADR-0041); mean rounds from the last round's number; P0 and P1 per pull request from `review.md` only,
   distinct findings (a `carried:` row is a repeat), with its own sample. Open deferred findings are the
   current count.
6. **Missing values.** `null` with a reason, rendered "unknown", "no data" or "unavailable", never 0. A
   measure whose source is unavailable carries that source's reason.

### Consequences
- Good: every reader gets the same numbers; the definitions have Python tests on synthetic repositories.
- Good: the card works offline for merged pull requests from git and the files; GitHub adds the times.
- Bad: the document grows by about a kilobyte per pull request.
- Bad: the change failure rate and time to restore depend on Bugs being typed and fixes naming them; the
  first commit is the branch's oldest commit after any rebase.
- Bad: pull requests older than the newest 300 or merged before GitHub's 90-day run retention have unknown
  GitHub facts.
- Neutral: schema 2 breaks no consumer today – `scripts/factory_dashboard.py` is not managed in products and
  core's application is built with the document in the same run (ADR-0074).

### Confirmation
- `scripts/tests/test_factory_dashboard.py`: fact records, the record and line rules, windows and their
  boundaries, the review metrics, GitHub unavailable, the local cache's lifetime.
- `node dashboard/scripts/check-contract.mjs` on the snapshot (CI `Dashboard snapshot`).
- Vitest and the end-to-end states of Delivery and Execution with axe and visual baselines.

## Pros and Cons of the Options

### 1. Facts and windows in the contract
- Good: one implementation; deterministic; offline-capable where git suffices.
- Bad: a larger document; the windows are fixed at build time.

### 2. Windows in the application
- Good: a smaller document; any window possible.
- Bad: a second implementation in TypeScript; US-18 would redo it.

### 3. A separate metrics document
- Good: the dashboard contract stays as it is.
- Bad: two documents to build, version and keep in step; the card needs both.

## More Information
- Refines ADR-0062 (the contract's content); reads ADR-0096's record; keeps ADR-0084's overlay unchanged.
- Related: FR-37, FR-38, FR-22, CR-007, ADR-0041, ADR-0074, ADR-0095; roadmap US-19 (#237), US-20 (#238),
  US-18; spec 237, spec 238.
