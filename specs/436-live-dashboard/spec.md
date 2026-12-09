# Feature Specification: Live open pull requests on the published dashboard

**Feature Branch**: `feat/436-live-dashboard`

**Created**: 2026-12-09

**Status**: Draft

**Input**: User description: "Issue #436, type feat. US-41 Live open pull requests on the published dashboard (grounded input: the issue body of #436, decisions of the feature grilling 2026-12-09)."

## Clarifications

### Session 2026-12-09 (maintainer, feature grilling of #436, `af-grilling`)

Facts checked before the grilling: without a token the GitHub REST API allows 60 requests an hour
per IP address, and a `304 Not Modified` answer to a conditional request still counts against that
limit (measured: 59 → 58 → 57 for two 304 answers); the API answers cross-origin reads with
`Access-Control-Allow-Origin: *` and exposes `ETag` and the `X-RateLimit-*` headers; core's
`develop` has no branch protection on GitHub (ADR-0002: protection by convention), so it has no
required checks; a recent pull request head carried 28 check runs and no commit statuses.

- Q: How does the live read spend its request budget? → A: one load when the page opens and a
  "Refresh" button, no polling; requests are conditional (`ETag`); the final CI result of a head
  SHA (every check finished) is kept, so a pull request whose CI finished costs no request; no
  refresh starts when the remaining limit is below what it needs, and a banner names the reset time.
- Q: How is the live CI state of a head computed? → A: parity with the snapshot: the check runs
  and the commit statuses of the head SHA, each paged, through one pure rule that mirrors the
  snapshot's `checks()` (failure, else pending, else success; none without checks). The same rule
  takes a later server-side source (US-18). Counting only the required checks is recorded in
  ADR-0084 as a later option: today it would make the live state differ from the snapshot.
- Q: Is there a Content-Security-Policy? → A: yes, as a `<meta>` element in the built page only
  (Pages sets no headers): `default-src 'self'; connect-src 'self' https://api.github.com;
  style-src 'self' 'unsafe-inline'; object-src 'none'; base-uri 'self'; form-action 'none'`; an
  end-to-end test fails on any policy violation.
- Q: How are the end-to-end tests and visual baselines done? → A: the tests never reach the
  network: a default route for `api.github.com` answers from the fixture, and scenarios cover a
  pull request opened after the snapshot, 403/429, 404 and a network error, with axe; the new
  baselines are rendered locally in the pinned Playwright container.
- Q: Does the browser read live in the local mode (`factory dashboard`)? → A: no; the local mode
  already refreshes through `gh` with the developer's token. The browser reads live only on a
  snapshot of a public repository.
- Q: What happens to a collision whose pull request is no longer open live? → A: it is hidden,
  on the work page and in the overview's count; the other collisions stay from the snapshot.
- Q: How are the decisions recorded? → A: ADR-0084 (proposed) and a new FR-54 (Should) beside
  FR-33, whose text does not change; no change request.
- Q: Where is the "Refresh" button? → A: in the source label of each panel that shows live data;
  one shared refresh for the whole application, disabled while it runs and when the limit does not
  cover it.
- Q: What does a refresh show when one of its requests fails? → A: nothing of it: a refresh is
  atomic; on any error the panels keep their previous source (the snapshot or the previous live
  read) with a banner that names the cause, never a mix of sources in one table.

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Open pull requests as they are now (Priority: P1)

A team member opens the published dashboard of a public repository. "Work in progress" lists the
pull requests that are open now – also one opened after the last snapshot – with title, author,
branch, draft flag, updated time, the CI state of its head and the roadmap item its branch names.
Review verdict and Spec Kit artefacts stay those of the snapshot; a pull request the snapshot does
not know shows "–, next snapshot" there.

**Why this priority**: it is the reason for the feature: the published snapshot lags behind the
open pull requests until the next push to `develop`.

**Independent Test**: serve a snapshot and an API that knows one more open pull request and one
pull request fewer; the list shows the API's open pull requests with their CI states.

**Acceptance Scenarios**:

1. **Given** a snapshot of a public repository and an API that lists a pull request opened after
   the snapshot, **When** the page opens, **Then** that pull request appears with its CI state and
   "–, next snapshot" for review and artefacts.
2. **Given** a pull request in the snapshot that is closed now, **When** the page opens, **Then**
   it is not listed, and no collision with it is shown.
3. **Given** a pull request whose head has a failed check run, **When** the live read ends,
   **Then** its CI state is failure, and the overview counts it among the failing pull requests.

---

### User Story 2 - Know where each panel's data comes from (Priority: P1)

On every page each panel names its source and time: "live, 18:52" for live data, "snapshot of
`develop` @ `<sha>`, 17:42" for the snapshot, "local, 18:52" in the local mode. The panels with
live data carry the "Refresh" button in that label.

**Why this priority**: mixed sources on one page are misleading without it.

**Independent Test**: open each page on a snapshot with a working API; every panel shows a
source label, and only the live panels show "live" and "Refresh".

**Acceptance Scenarios**:

1. **Given** a successful live read, **When** any page is shown, **Then** the open pull request
   panels say "live, <time>" and the other panels say "snapshot of `develop` @ `<sha>`, <time>".
2. **Given** the local mode, **When** any page is shown, **Then** every panel says
   "local, <time>" and no request reaches the GitHub API.
3. **Given** a live read, **When** the user presses "Refresh", **Then** the live panels show the
   new data and the time of that refresh.

---

### User Story 3 - A clear fallback when the API refuses (Priority: P1)

When the API refuses (403 or 429 from the request limit), the repository is not readable (404,
for example a private repository) or the network fails, the dashboard keeps showing the snapshot
(or the previous live read) and a banner names the cause; for a limit, the time it resets.

**Why this priority**: an anonymous limit of 60 requests an hour per address is easy to reach in
a shared office network.

**Independent Test**: answer 403 with a reset time, then 404, then a network error; each time
the panels keep their previous source and a banner names the cause.

**Acceptance Scenarios**:

1. **Given** the API answers 403 or 429, **When** a read runs, **Then** the panels keep the
   previous source and a banner names the limit and its reset time.
2. **Given** the remaining limit is lower than what a refresh needs, **When** the user looks at
   the live panel, **Then** "Refresh" is disabled and the label names the reset time, and no
   request is sent.
3. **Given** the third of five requests fails, **When** the refresh ends, **Then** no live data of
   that refresh is shown.

---

### User Story 4 - A source that can be replaced (Priority: P2)

A maintainer later replaces the anonymous browser read with a server-side source (US-18, private
organisation repositories) without touching the views: the live source returns the snapshot's
shape and the views read only that shape and the per-panel provenance.

**Why this priority**: it keeps US-18, US-19 and US-20 cheap; the views do not change for them.

**Independent Test**: a test source that returns a fixed overlay changes what the views show
without any change in the views.

**Acceptance Scenarios**:

1. **Given** a different live source behind the same interface, **When** the provider uses it,
   **Then** the views show its data and labels without a change in the views.

### Edge Cases

- A private repository or a snapshot without `repository.name`: no request; the panels keep the
  snapshot label.
- More than 100 open pull requests: the list is marked truncated, as the snapshot marks it.
- A head SHA without checks: CI state "none".
- More than 100 check runs or statuses on one head: every page is read before the state is set.
- The live read returns while the user is on another page: the shared state updates every page.
- The fixture or snapshot is from the local mode: no live layer at all.
- A pull request whose branch names no issue: item "–".

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: On a snapshot (`generated.mode` = `snapshot`) of a public repository the dashboard
  MUST read the open pull requests of the repository from the public GitHub REST API without a
  token, once when the application opens and again only when the user presses "Refresh".
- **FR-002**: The live read MUST yield the open pull requests in the snapshot's shape
  (`dashboard.schema.json`): number, title, URL, author, branch, draft flag, created and updated
  time, issue and item from the branch name, and the CI state of the head SHA.
- **FR-003**: The CI state MUST follow one rule shared with the snapshot: the check runs (latest
  per check) and the commit statuses of the head SHA; failure when any failed, success when all
  finished with a passing result, none without any, pending otherwise.
- **FR-004**: Review verdict, Spec Kit artefacts, files, specs and path of a pull request the
  snapshot knows MUST stay from the snapshot; for a pull request it does not know, the views MUST
  show "–, next snapshot" in review and artefacts.
- **FR-005**: Collisions MUST stay from the snapshot, except that a collision with a pull request
  that is not open in the live read MUST be hidden.
- **FR-006**: Requests MUST be conditional (`If-None-Match` with the last `ETag`); the CI state of
  a head whose checks all finished MUST be reused without a request.
- **FR-007**: A refresh MUST first read the remaining limit (a read that does not count against
  it) and MUST NOT send any counted request when the remaining limit is lower than its estimate
  (1 + 2 per open pull request of the last read, or of the snapshot, whose CI is not final); once
  the list names the heads, it MUST NOT read their CI when the limit left is lower than 2 per head
  whose CI is not final (pages beyond the first 100 check runs or statuses of a head are not
  counted ahead); the label MUST then name the reset time and "Refresh" MUST be disabled until then.
- **FR-008**: A refresh MUST be atomic: on a 403 or 429, a 404, any other failed answer or a
  network error the panels MUST keep their previous source, and a banner MUST name the cause (and
  the reset time for a limit).
- **FR-009**: Every panel of every page MUST show its source and time: "live, <time>",
  "snapshot of `<branch>` @ `<short sha>`, <time>" or "local, <time>"; the panels with live data
  MUST carry the "Refresh" button.
- **FR-010**: The local mode and a private repository MUST NOT send any request to the GitHub
  API.
- **FR-011**: The live source MUST sit behind an interface that returns the overlay in the
  snapshot's shape with its provenance; the views MUST NOT know which source produced it.
- **FR-012**: The built page MUST carry a Content-Security-Policy `<meta>` element:
  `default-src 'self'; connect-src 'self' https://api.github.com; style-src 'self' 'unsafe-inline';
  object-src 'none'; base-uri 'self'; form-action 'none'`.
- **FR-013**: The end-to-end tests MUST NOT reach the network and MUST fail on a policy violation.
- **FR-014**: The feature MUST NOT change `scripts/factory_dashboard.py`, the triggers of
  `.github/workflows/dashboard.yml` or the permissions of any workflow.

### Key Entities

- **Live overlay**: the open pull requests in the snapshot's shape, the time of the read and the
  set of pull request numbers the snapshot does not know.
- **Provenance**: per panel, the source (`live`, `snapshot`, `local`), its time and, for a
  snapshot, its branch and head.
- **Rate limit**: the last known limit, remaining requests and reset time.
- **CI rollup**: the check runs and commit statuses of one head and the state the shared rule
  gives them.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: A pull request opened after the last snapshot is listed within one page load or one
  "Refresh", without waiting for a push to `develop`.
- **SC-002**: A refresh with five open pull requests whose CI has finished costs at most one
  request against the anonymous limit.
- **SC-003**: Every panel of every page names its source and time (checked by the end-to-end tests
  on all nine pages).
- **SC-004**: In each of the four failure cases (403, 429, 404, network error) the user sees the
  previous data and a banner naming the cause; no page shows an error state.
- **SC-005**: No request leaves the browser in the local mode or for a private repository.

## Assumptions

- The published dashboard is read by a handful of people; 60 requests an hour per address suffice
  with the reuse of finished CI states and a manual refresh.
- The repository of core and its pilots are public; a private repository keeps the snapshot
  (US-18 brings a server-side source for it later).
- The snapshot's `repository.name` is `owner/name` (`gh repo view --json nameWithOwner`).
- The browser keeps the `ETag`s and the finished CI states for the session only.

## Sources *(mandatory)*

| Source | Reference | Used for |
|---|---|---|
| #436 | issue body, 2026-12-09 | scope, decisions, acceptance |
| FR-33 | `docs/requirements/requirements.md` | the dashboard's views and the snapshot this feature overlays |
| FR-54 | `docs/requirements/requirements.md` (proposed in this feature) | the requirement this feature implements |
| ADR-0084 | `docs/adr/ADR-0084-…` (proposed in this feature) | the decision this feature records |
| ADR-0062 | `docs/adr/ADR-0062-…`, "Publication" and its consequences | the snapshot, the local mode and "no live team view" |
| ADR-0002 | protection of `develop` by convention | why there are no required checks to count |
| US-21 | `specs/235-dashboard-app/` | the views, the provider and the end-to-end setup this feature changes |
| US-18 | `docs/roadmap.md` | the later server-side source the interface must admit |
| https://docs.github.com/en/rest/using-the-rest-api/rate-limits-for-the-rest-api | read 2026-12-09 | the anonymous limit of 60 requests an hour |
| https://docs.github.com/en/rest/using-the-rest-api/best-practices-for-using-the-rest-api | read 2026-12-09 | conditional requests; measured: an anonymous 304 counts |
