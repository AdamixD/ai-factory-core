# Feature Specification: Delivery metrics on the dashboard (#237)

**Feature Branch**: `feat/237-delivery-metrics`

**Created**: 2026-12-10

**Status**: Draft

**Input**: User Story #237 (roadmap US-19, epic E7 #379, FR-37, CR-007): the dashboard shows delivery
metrics – the execution card of a roadmap item or a pull request (issue → first commit → pull request →
merge, review rounds and verdicts with P0–P3, failed CI runs, size, tasks, and the Spec Kit step durations
and agent usage from US-20's execution record, or "no data"), DORA-like aggregates in a window (since the
latest release, 30 or 90 days) each with its sample size, and the AI review metrics.

## Clarifications

### Session 2026-12-10 (feature grilling with the coordinating session, which answers for the maintainer under the delegation of 2026-12-09)

- Q: Where are the numbers computed? → A: In the dashboard contract script. `dashboard.json` gets a new
  required part `delivery`: one fact record per merged pull request and the aggregates already computed for
  the three windows, anchored at the document's `generated.at`, every median with its sample size. The
  application only renders. A new required part of a closed schema raises `schema` from 1 to 2; the
  application reads 2 only. The pull request explains why this breaks no consumer today.
- Q: Which sources give which measure? → A: git gives the merges with their dates, type and issue (the squash
  subject), the size (files, added and deleted lines of the squash commit), the `Usage:` line and the lean
  path's `Review:` line (the squash body is the pull request description) and the release tags; the
  repository's files give the review rounds and their P0–P3 (`review.md`), the tasks (`tasks.md`) and the
  execution record (`usage.json`, validated by the rules of `scripts/execution_record.py`; anything else is
  "no data"); GitHub gives the pull requests' opening and merge times and their first commit's time (the
  newest 300 merged), the issues (open and closed, with their type and opening time) and the failed CI runs.
  Without GitHub the git and file measures stay and the others are "unavailable" with the reason (FR-22).
- Q: How are the aggregates defined? → A: A window is (start, `generated.at`]; start is the latest release
  tag's date, or 30 or 90 days back. Merge frequency: the pull requests merged into `develop` in the window,
  and per week. Release frequency: the `v*` tags (patches included) in the window, and per week; the "since
  the latest release" window shows that release and the days since it instead. Lead time: the median from a
  pull request's opening to its merge over those merged in the window. Change failure rate, labelled an
  approximation: the Bugs opened in the window over the `feat` pull requests merged in the window, both
  counts shown. Time to restore: the median from a Bug's opening to the first merge of a `fix` or `hotfix`
  pull request whose subject names the Bug, over such fixes merged in the window; a Bug without a merged fix
  is not counted. Every aggregate shows its window and its sample size; "unknown" is never shown as 0.
- Q: How are the AI review metrics defined? → A: Over the pull requests merged in the window that have a
  review record. First-round pass rate: on the full path round 1 of `review.md` has verdict `pass` or `pass
  with remarks`; on the lean path the description's `Review:` line names round 1 with a passing verdict (a
  passing round ends a review, ADR-0041). Mean rounds: the last round's number on both paths. P0 and P1 per
  pull request: summed over every round of `review.md` – the full path only, with its own sample size,
  because the lean line has no findings. Open deferred findings: the current count, not windowed. A pull
  request without any record is left out of the sample.
- Q: Where is the execution card shown? → A: A new page Delivery (`/delivery`) with a window switch, the
  aggregate and AI review tiles and a table of the window's merged pull requests; and an execution card
  page `/delivery/execution?pr=<n>` or `?item=<id>` (an item shows the cards of all its pull requests), linked from
  the Delivery table, Work in progress, the Plan board's item cards and the graph's details for item and
  pull request nodes. It is deep-linkable on Pages.
- Q: What does a card hold? → A: The issue's opening, the first commit, the pull request's opening and the
  merge with the three durations between them; the review rounds (number, date, verdict, P0–P3) or the lean
  line; the failed CI runs before the merge; the size (files, +/−); the tasks done and total; and from the
  record the step durations (a step's start to the next known start, the last one to the merge – or to the
  measurement while the pull request is open – with its source: a session, or the commits as an
  approximation) and per tool the tokens (the four token fields of the attributed `all` totals), the
  requests apart, the active and the waiting time and the unattributed work apart, never added; `null` is
  "unknown"; the card always says "measured at <short head>", because the record's own commit comes after
  the head it measured and later commits may follow. On the lean
  path or without a file the `Usage:` line (the squash body, or an open pull request's description) gives
  the usage and the steps are "no data"; `Usage: unknown (…)`, a missing line or an invalid record is "no
  data". An open pull request gets the same card with what exists so far.
- Q: How are failed CI runs read, and what does GitHub cost? → A: One paged list of failed workflow runs per
  build; a run counts for a pull request when its event is `pull_request`, its head branch is the pull
  request's and it started before the merge; conclusions `failure`, `timed_out` and `startup_failure`
  (`cancelled` is a superseded run). A pull request merged before the oldest run GitHub still keeps
  (90 days) has "unknown". The snapshot job gets `actions: read`. In the local mode the delivery reads are
  cached for 10 minutes; the rest stays at 60 seconds.
- Q: Which records change? → A: ADR-0097 (proposed) records the sources, the definitions, the windows, the
  meanings of "no data", "unknown" and "unavailable" and schema 2. The roadmap row US-19 is `done` in the
  pull request, its After is `US-21` only (T-21, the unrelated contract spike, dropped) and its notes cite
  ADR-0096 and ADR-0097. FR-37 becomes `implemented` in the same pull request: it follows from the accepted
  rule of ADR-0076 (FR statuses follow their items; CI `Roadmap` enforces it), not a new decision
  (coordinator, 2026-12-10). Not breaking (ADR-0074). Jira: `–`.
- Q: How is it tested? → A: Python unit tests of the facts and definitions on synthetic repositories and
  synthetic GitHub answers; Vitest for the pages; Playwright end-to-end with axe for Delivery and the card,
  with new visual baselines rendered in the pinned container; review axes spec, standards, contract and ui.

## User Scenarios & Testing *(mandatory)*

### User Story 1 - The execution card of a pull request or an item (Priority: P1)

A maintainer opens the card of a merged pull request (or a roadmap item) and sees how its work went: when
the issue was opened, when work started, when the pull request opened and merged, how many review rounds it
took and what they found, how many CI runs failed, how big it was, its tasks, and – where the execution
record exists – how long each Spec Kit step took and what the agent used.

**Why this priority**: it is the per-item view FR-37 names first and the only reader of US-20's record.

**Independent Test**: a synthetic repository with a merged full-path pull request carrying `review.md`,
`tasks.md` and a valid `usage.json`, and a merged lean pull request with `Usage:` and `Review:` lines in its
squash body; the document's fact records and the card page show the expected values; an invalid record shows
"no data".

**Acceptance Scenarios**:

1. **Given** a merged full-path pull request with a valid record, **When** its card opens, **Then** the
   timeline, rounds with P0–P3, failed CI runs, size, tasks, step durations with their sources and the usage
   per tool are shown, unknown values say "unknown".
2. **Given** a merged lean pull request with a `Usage:` line, **When** its card opens, **Then** the usage
   comes from the line, the steps say "no data" and the review comes from the `Review:` line.
3. **Given** a record of another schema or version, or `Usage: unknown (…)`, **When** the card opens,
   **Then** the usage and the steps say "no data".
4. **Given** a roadmap item with two pull requests, **When** its card opens, **Then** both cards are shown.
5. **Given** a record, **When** the card opens, **Then** it says "measured at <short head>" with the
   measurement time.
6. **Given** an open pull request, **When** its card opens, **Then** it shows the times so far, its CI state
   and its review comment, and no merge.

---

### User Story 2 - DORA-like aggregates in a window (Priority: P1)

A maintainer opens Delivery, picks a window (since the latest release, 30 or 90 days) and sees merge and
release frequency, the median lead time, the change failure rate as an approximation and the median time to
restore, each with its sample size.

**Why this priority**: the aggregates answer "are we getting faster or slower" for the release.

**Independent Test**: synthetic merges, tags, pull request times and Bugs with known dates give known
values for each window in the document; the page shows them with their sample sizes.

**Acceptance Scenarios**:

1. **Given** merges in and out of a window, **When** the window is chosen, **Then** only the merges inside
   (start, generated] are counted, and per week.
2. **Given** an even number of lead times, **When** the median is computed, **Then** it is the lower-rounded
   mean of the two middle values, in whole seconds, with its sample size.
3. **Given** no GitHub, **When** Delivery opens, **Then** merge and release frequency show, and lead time,
   change failure rate and time to restore say "unavailable" with the reason.
4. **Given** a window with no sample, **When** it is shown, **Then** the median says "no sample (n = 0)",
   never 0.

---

### User Story 3 - AI review metrics (Priority: P2)

A maintainer sees, for the window, the share of pull requests that passed review in the first round, the
mean number of rounds, the P0 and P1 findings per pull request and the open deferred findings.

**Why this priority**: it measures the AI review the factory depends on; it reuses records that exist.

**Independent Test**: synthetic `review.md` records and lean `Review:` lines give known rates and means.

**Acceptance Scenarios**:

1. **Given** a full-path pull request whose round 1 was blocked, **When** the metrics are computed, **Then**
   it is not a first-round pass and its rounds count is its last round's number.
2. **Given** a lean pull request with `Review: round 1 …, verdict pass`, **When** the metrics are computed,
   **Then** it is a first-round pass and it is not in the P0/P1 sample.
3. **Given** a merged pull request without any record, **When** the metrics are computed, **Then** it is in
   no sample.

### Edge Cases

- A squash subject without an issue or a pull request number: not a merged pull request (as today).
- A pull request merged after the 300 newest GitHub returns, or before GitHub's 90-day run retention: its
  GitHub facts are "unknown", the git facts stay.
- A Bug fixed by several pull requests: the first merge counts.
- A tag date equal to the window start: outside the window (the window is open at its start).
- No release tag: the "since the latest release" window is "unavailable" (no start), the others work.
- `usage.json` that is not JSON: "no data", the build does not fail.
- An item without an issue, or with an issue no merged or open pull request names: its card says there is
  no pull request yet.
- A request for `/delivery/execution` with an unknown number or item: an empty state, not an error.

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: The contract script MUST add a required part `delivery` to `dashboard.json` and raise its
  `schema` to 2; the application MUST read schema 2 only.
- **FR-002**: `delivery` MUST hold one fact record per merged pull request of the integration branch (issue,
  type, merge time and SHA, size, lean or full path, spec directory, tasks, review rounds or lean review line,
  usage, and the GitHub facts: opening time, first commit time, issue opening time, failed CI runs – each
  `null` when unknown) and the same facts for each open pull request it can.
- **FR-003**: The execution record MUST be read from `specs/<dir>/usage.json` and accepted only when the
  rules of `scripts/execution_record.py` find no problem; the `Usage:` line MUST be read with the regex of
  spec 238 `contracts/usage-line.md`; anything else MUST be "no data".
- **FR-004**: Step durations MUST run from a step's start to the next known start, the last to the merge
  (or to the record's measurement while open), each with its source.
- **FR-005**: `delivery.windows` MUST hold, for `release`, `30` and `90`, the window's start and end, the
  merge and release counts, the median lead time, the change failure rate counts, the median time to
  restore and the AI review metrics, each median and rate with its sample size; a measure needing GitHub
  MUST be `null` with GitHub's reason when GitHub is unavailable.
- **FR-006**: The application MUST add the page Delivery with the window switch and the page Execution
  (`/delivery/execution?pr=` and `?item=`), linked from Delivery, Work in progress, the Plan board and the graph's
  details.
- **FR-007**: The application MUST show "unknown", "no data" or "unavailable" and never 0 for a missing value,
  label the change failure rate as an approximation, show every sample size and show "measured at <short
  head>" for a record.
- **FR-008**: The local mode MUST read the delivery's GitHub data at most every 10 minutes; the snapshot job
  MUST have `actions: read`.
- **FR-009**: Every new text MUST exist in English and Polish.

### Key Entities

- **Delivery fact record**: one merged or open pull request with its times, size, review, tasks, CI and usage.
- **Window**: a time range with its aggregates and their sample sizes.
- **Usage**: per tool the tokens, requests, active, waiting and unattributed time, and the step durations,
  or "no data" with the reason.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: For the synthetic repository of the tests, every aggregate of the three windows equals the
  value computed by hand, and each carries its sample size.
- **SC-002**: The card of every merged pull request of the synthetic repository opens from Delivery, Work,
  Plan and the graph in at most one click and passes axe in light and dark mode.
- **SC-003**: No missing value is rendered as 0 in any visual baseline of Delivery or the card.
- **SC-004**: A snapshot of core itself builds and passes the contract check with schema 2.

## Assumptions

- The merge train squashes every pull request and writes its description into the squash body.
- Core's pull requests are few (hundreds), so one fact record per merged pull request fits the document.
- GitHub keeps workflow runs for 90 days; older runs are "unknown".
- Only core's own application reads `dashboard.json` today: `scripts/factory_dashboard.py` is not managed
  in products and US-17 (the dashboard in products) is planned.

## Sources *(mandatory)*

**Jira**: –

| Source | Reference | Used for |
|---|---|---|
| #237 | issue body, 2026-12-10 | scope of US-19 |
| FR-37 | requirements register | acceptance criterion |
| CR-007 | change requests register | origin of the delivery metrics |
| ADR-0062 | Decision Outcome | the contract, its versioning, the two modes |
| ADR-0084 | Decision Outcome | the live overlay keeps the snapshot's shape |
| ADR-0096 | Decision Outcome | the execution record and the `Usage:` line |
| ADR-0041 | Decision Outcome | a passing round ends a review; the lean `Review:` line |
| ADR-0074 | Decision Outcome | the breaking-change rule |
| `specs/238-execution-record/` | `data-model.md`, `contracts/usage-line.md` at befff722 | the record's shape and the line's regex |
| US-19 grilling | coordinator, 2026-12-10 | the Clarifications above |
