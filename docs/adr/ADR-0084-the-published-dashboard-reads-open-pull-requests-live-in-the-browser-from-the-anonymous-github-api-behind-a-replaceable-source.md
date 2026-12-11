---
status: accepted
date: 2026-12-09
decision-date: 2026-12-09
deciders: Adam Dąbkowski
supersedes:
superseded-by:
refines: ADR-0062
---
# ADR-0084 The published dashboard reads open pull requests live in the browser from the anonymous GitHub API, behind a replaceable source

## Context and Problem Statement
The dashboard's CI snapshot (ADR-0062, FR-33) is published to GitHub Pages only on a push to
`develop` or `main` or on dispatch: pull requests never run with a write token (no
`pull_request_target`, no `workflow_run`; the maintainer's choice of 2026-12-06, spec 235). So
"Work in progress" on Pages shows the open pull requests of the last push, and ADR-0062 names
"no live team view" as a drawback. Several people will soon read the Pages dashboard; the local
live mode (`factory dashboard`) serves only the developer who runs it. Core and its pilot
products are public.

How does the published dashboard show the open pull requests as they are now, without a token,
a server or a change to the CI triggers and permissions, and without closing the door to a
server-side source for private repositories (US-18) and to the snapshot-based delivery metrics
(US-19, US-20)?

Facts (measured 2026-12-09 against `api.github.com`): without a token the REST API allows 60
requests an hour per IP address; a `304 Not Modified` answer to a conditional request still
counts against that limit (59 → 58 → 57); `GET /rate_limit` and the CORS preflight do not count;
the API answers cross-origin reads (`Access-Control-Allow-Origin: *`), accepts `If-None-Match`
in a preflight and exposes `ETag` and the `X-RateLimit-*` headers; core's `develop` has no branch
protection on GitHub (ADR-0002), so it has no required checks; a pull request head carried 28
check runs and no commit statuses.

## Decision Drivers
- no token in the page, no server, no change to `dashboard.yml` triggers or CI permissions
- the views must not know where a part of the document comes from
- the same CI state as the snapshot for the same head
- the anonymous budget is small and shared by everyone behind one address
- a failure must leave a readable page, never an error state
- a later server-side source (US-18) replaces the browser source without touching the views

## Considered Options
1. A live source in the browser over the snapshot: the anonymous REST API, the snapshot's shape,
   per-part provenance, a manual refresh
2. Publish to Pages on pull request events too (`pull_request_target` or `workflow_run`)
3. A scheduled workflow that rebuilds the snapshot every few minutes
4. A small server (or edge function) with a token that serves the live parts

## Decision Outcome
Chosen option: "1", because it needs no token, no server and no CI change, and its interface is
the seam where option 4 can come later for private repositories.

- **Where.** Only on a snapshot (`generated.mode` = `snapshot`) whose GitHub part was read and
  whose repository is public with a known `owner/name`. The local mode keeps its `gh` refresh
  and never asks the public API; a private repository keeps the snapshot.
- **What is live.** The open pull requests: number, title, URL, author, branch, draft flag,
  created and updated time, the issue and roadmap item from the branch name (`BRANCH` of
  `scripts/ci/process_rules.py`), and the CI state of the head SHA. Review verdict, Spec Kit
  artefacts, files, specs and path stay from the snapshot; a pull request the snapshot does not
  know shows "–, next snapshot". Collisions stay from the snapshot, without those whose pull
  requests are no longer both open.
- **CI state.** One rule for the snapshot, the live source and a later server source: the mirror
  of `checks()` of `scripts/factory_status.py` over the head's check runs (`filter=latest`) and
  combined commit statuses, each paged: a failure anywhere fails; all finished with a passing
  result passes; none is `none`; otherwise `pending`. Counting only the required checks of the
  base branch (readable without a token from `GET /repos/{o}/{r}/branches/{base}`) is a later
  option: today it would make the live state differ from the snapshot, and core has no required
  checks.
- **Budget.** One read when the page opens, then only the "Refresh" button, no polling. A refresh
  reads `GET /rate_limit` first (free) and sends nothing when the remaining limit is below its
  estimate, 1 + 2 × the open pull requests of the last read (or the snapshot) whose CI is not
  final; once the list names the heads, it reads their CI only when the limit left covers 2 per
  head without a final state (pages beyond the first 100 check runs or statuses are not counted
  ahead, and every page is read). A head whose checks all finished keeps its state for the page's
  life (a re-run on the same head is not seen until a reload). Requests carry
  `If-None-Match`: anonymous 304s still count, so this saves transfer and readies the code for a
  token-backed source, where 304s are free.
- **Atomic refresh.** A refresh succeeds whole or changes nothing: on 403 or 429 from the limit
  (with its reset time), 404, another status, an answer the page cannot read, a network error or a
  fault of the page itself, the panels keep their previous source and a banner names the cause,
  what to do and what the list shows.
- **Provenance per panel.** The provider gives the document in the snapshot's shape
  (`dashboard.schema.json`) and, beside it, the source of each part (`document`,
  `pull-requests`): `live`, `snapshot` (branch, head and time) or `local`. Every panel of every
  page shows the sources of the parts it shows ("live, 18:52", "snapshot of `develop` @ `<sha>`,
  17:42", "local, 18:52") and, where a live source provides a part, the "Refresh" button.
- **Replaceable source.** `LiveSource` (`dashboard/src/api/live.ts`) declares the parts it
  provides, whether it applies to a document, its budget and an atomic read; the provider takes
  any implementation. A server-side source for private repositories (US-18) implements the same
  interface and may provide more parts.
- **Content-Security-Policy.** The built page carries a `<meta>` policy (Pages sets no headers):
  `default-src 'self'; connect-src 'self' https://api.github.com; style-src 'self'
  'unsafe-inline'; object-src 'none'; base-uri 'self'; form-action 'none'`. A `<meta>` policy
  cannot set `frame-ancestors`. Zod runs `jitless`, so it never probes `new Function`.

### Consequences
- Good: the team sees today's open pull requests and their CI on Pages without a token, a server
  or a CI change; the snapshot remains the record.
- Good: each panel says how old its data is; a mixed page is no longer misleading.
- Good: the views read one shape; US-18, US-19 and US-20 do not change them.
- Bad: an office behind one address shares 60 requests an hour; with many open pull requests
  whose CI runs, a few refreshes use it up until the reset.
- Bad: a re-run of checks on an unchanged head is not seen until the page reloads.
- Neutral: review verdicts, artefacts and new collisions still wait for the next snapshot.

### Confirmation
- Vitest: the CI rule against the snapshot's cases and its constants against the Python ones
  (`dashboard/parity.rules.test.ts` reads `FAILED`, `PASSED`, `BRANCH_TYPES` and `SEGMENT`), the overlay against `dashboard.schema.json`,
  the source with a fake `fetch` (304 reuse, final states, paging, each failure), the provider
  (one read, refresh, the budget, atomic failure, never in the local mode or for a private
  repository) and the labels on every page.
- End-to-end on the built page with a stubbed `api.github.com` (no request leaves the test): the
  live work page and overview, a refresh, 403, 404 and no connection, and every page in the local
  and the snapshot mode without a policy violation or a request to another host.
- Review: no token, no new CI trigger or permission, no change to `scripts/factory_dashboard.py`.

## Pros and Cons of the Options

### 1. Live source in the browser
- Good: no secret, no server, no CI change; the seam for a server source.
- Bad: the anonymous limit; only public repositories.

### 2. Publish on pull request events
- Good: one source of truth, no client code.
- Bad: needs `pull_request_target` or `workflow_run`, which the maintainer ruled out for security
  (spec 235); still lags by a CI run.

### 3. Scheduled rebuild
- Good: no client code; works the same for every reader.
- Bad: Actions minutes for every run; still minutes behind; schedules are delayed under load.

### 4. A server with a token
- Good: private repositories, 5000 requests an hour, free 304s.
- Bad: a server to run and secure and a token to keep; the right step for US-18, not for a public
  core today.

## More Information
- FR-54, FR-33, ADR-0062, ADR-0002; US-41 (#436), spec `specs/436-live-dashboard/`.
- https://docs.github.com/en/rest/using-the-rest-api/rate-limits-for-the-rest-api and
  https://docs.github.com/en/rest/using-the-rest-api/best-practices-for-using-the-rest-api (read 2026-12-09).
