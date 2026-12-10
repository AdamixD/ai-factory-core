# Research: delivery metrics (spec 237)

## R1 – Where the numbers are computed
- Decision: in `scripts/factory_dashboard.py`; the document carries facts and the three windows (grilling Q1).
- Rationale: one implementation of the definitions, tested in Python; deterministic from `generated.at`;
  readable by any later consumer (US-18) without redoing them.
- Alternatives: the application computes the windows (a second implementation in TypeScript).

## R2 – Merged pull requests from GitHub in one query
- Decision: `gh api graphql` on `repository.pullRequests(baseRefName: <integration>, states: [OPEN, MERGED],
  orderBy: CREATED_AT DESC, first: 100)`, at most 3 pages, reading `number`, `createdAt`, `mergedAt`,
  `headRefName`, `additions`, `deletions`, `changedFiles` and `commits(first: 1)` → `authoredDate`.
- Rationale: the squash merge drops the branch's commits from `develop`; GraphQL gives the first commit of
  100 pull requests per call, REST would need a call per pull request. `GITHUB_TOKEN` can read it.
- Alternatives: `gh pr list --json commits` (every commit of every pull request: far larger answers).

## R3 – Failed CI runs
- Decision: `gh run list --status failure|timed_out|startup_failure --limit 1000`, one call per status; a run
  counts for a pull request when `event` is `pull_request`, `headBranch` is its branch and it was created
  before the merge. `cancelled` is not a failure (the workflows cancel superseded runs). `actions: read` on
  the snapshot job.
- Rationale: three paged lists per build instead of a call per pull request; GitHub keeps runs 90 days.

## R4 – The execution record and the `Usage:` line
- Decision: import `execution_record.problems()` and its constants (`SCHEMA`, `VERSION`, `STEPS`,
  `tokens()`), read-only; parse the line with the regex of spec 238 `contracts/usage-line.md`.
- Rationale: the record's own rules, not a copy that can drift; the file is not modified.

## R5 – Counting findings
- Decision: the per-pull-request P0/P1 count reads every round's table and skips rows whose status is
  `carried: R<n>-<m>` (the same finding repeated, `check_review_record.CARRIED`).
- Rationale: `specs[].review[].findings` counts rows per round, so a carried finding would count twice.

## R6 – Local cache
- Decision: `GitHubCache.get(key, read, ttl=None)`; the delivery reads use 600 s, the rest stays 60 s.

## R7 – Schema number
- Decision: 2. The contract's own rule: "a breaking change raises `schema`"; a new required key of a closed
  schema is one for a strict reader. The only reader is core's application, built from the same commit
  (`factory_dashboard.py` is not managed in products; US-17 is planned), so no consumer breaks (ADR-0074).
