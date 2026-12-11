# Research: The cut-list notice only when GitHub actually cut a list (#601)

Grounded on `develop` at 1cf1fa8f and the published snapshot of 2026-12-11.

## R1 – How the snapshot knows a list was cut

- **Decision**: ask `gh pr list` and `gh issue list` for `--limit` one above the shown limit (101,
  201). A cut is the extra record arriving; the shown list drops it.
- **Rationale**: `gh` returns exactly `--limit` records when there are more, so a full list today is
  indistinguishable from a cut one. The extra record costs nothing (same call) and is exact.
- **Alternatives**: a separate count query (`gh api graphql … totalCount`): one more call on every
  build for the same answer. Raising the limits: moves the false notice, does not remove it.

## R2 – A pull request with more files than GitHub listed

- **Decision**: add `changedFiles` to the `gh pr list --json` fields. When `changedFiles` exceeds the
  listed files, or `changedFiles` is missing and the list reached 100, read
  `gh api --paginate repos/{owner}/{repo}/pulls/{n}/files --jq '.[].filename'` and use that list. A
  pull request is cut when its files, after this, are fewer than `changedFiles`, or when the read
  failed.
- **Rationale**: `gh pr list --json files` reads GraphQL `files(first: 100)` with no cursor (seen on
  #596: 100 of 116). REST `pulls/{n}/files` pages through up to 3,000 files. The read runs only for
  such pull requests, inside `read_github`, so it is cached with the rest (ADR-0062's 60 s).
- **Alternatives**: GraphQL with a cursor per pull request – more code for the same data; paginate
  every pull request – one call per open pull request on every build.
- **Seen**: on #596 GitHub counts 116 (REST `changed_files` 118 later) because it still compares the
  conflicting pull request against base `f0d40451`; 75 of its files are on `develop` already. The
  full read makes the list complete; the stale base itself stays out of scope (spec, Assumptions).

## R3 – The contract shape

- **Decision**: `github.cut = {"pull_requests": bool, "issues": bool, "files": [int, …]}`, required,
  additive in schema 2; `github.truncated` stays and equals `pull_requests or issues or bool(files)`.
- **Rationale**: the notice must name what was cut (spec FR-007); `files` holds pull request numbers
  so the live overlay can keep the ones still open. Keeping `truncated` keeps every reader of schema
  2 correct.
- **Alternatives**: a per-pull-request `files_cut` flag – the notice would have to scan the list, and
  the live layer replaces the list, losing it for pull requests it builds anew; a breaking rename –
  no gain.

## R4 – The live layer's cut

- **Decision**: when `GET pulls?state=open&per_page=100` returns 100, request
  `pulls?state=open&per_page=1&page=101` once; the list is cut when it returns a pull request.
  `applyOverlay` sets `cut.pull_requests` from the live read (the live list replaces the snapshot's),
  keeps `cut.issues`, and keeps the `cut.files` numbers still open; `truncated` is derived.
- **Rationale**: the `Link` header would need the shared `get` to return headers; the probe reuses
  `get` and costs one request only at a full page. The budget estimate adds 1 when the last list was
  full.
- **Alternatives**: read every page of open pull requests – the overlay would hold more than the
  snapshot's limit and need CI reads for each; not wanted (US-41 budget).

## R5 – The notice

- **Decision**: one `Alert` with one line per cut list, in this order: the open pull requests
  ("Only the first 100 open pull requests are shown."), the files ("Some changed files of #596 are
  missing; collisions with it may be incomplete."), the open issues ("Only the first 200 open issues
  were read; bugs and deferred findings may be missing."). Polish in `pl.ts`. Numbers from the
  constants are part of the text functions.
- **Rationale**: the maintainer asked that the notice show only when something is actually cut and
  say what; one alert keeps the page calm (FR-60: unavailable or incomplete is data, not an error).
- **Alternatives**: a mark on the pull request's row on Work – more UI for a rare case; can follow if
  wanted.

## R6 – Tests and baselines

- **Decision**: contract tests with the `gh` stub (taught `--limit` and `api …/pulls/N/files`, and a
  failing files read) at exactly, below and above each limit, with the limits patched small; Vitest
  for `read` (exactly 100, 101), `applyOverlay` and `GitHubNotice`. The existing e2e states have no
  cut list, so their baselines stay; review round 1 (R1-1, R1-6) added the states "overview github
  cut" and "overview github cut in polish", for axe (SC-004) and the screenshot comparison, with new
  baselines (`docs/runbooks/visual-baselines.md`). The limits shown in the notice are checked against
  Python by `dashboard/parity.rules.test.ts` (R1-4).
