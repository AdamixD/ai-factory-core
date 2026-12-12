# Feature Specification: Alarms and status semantics on Overview, the registers, Delivery and Graph (#643)

**Feature Branch**: `feat/643-alarms-status-semantics`

**Created**: 2026-12-11

**Status**: Draft

**Input**: Task #643 (roadmap T-100, epic E9 #534): the dashboard applies T-99's colour budget (#642, ADR-0113
proposed) to what needs attention. Overview's "What blocks us" reads like ordinary data, the registers do not show
what waits for a decision, the Delivery tiles give a number without saying whether it got better, and the Graph drew
planned items as warnings. The maintainer decided the scope in the dashboard visual review of 2026-12-11 and the
details below in the feature grilling of the same day.

## Clarifications

### Session 2026-12-11 (af-grilling, the maintainer)

- Q: Where do the Delivery change arrows get the previous window's values? → A: The dashboard contract computes
  them: each window gets an additive "previous" part with the same measures by the same definitions (ADR-0097: the
  contract computes, the page renders). The list of windows and the window selector stay T-90's (#577).
- Q: What is the previous window? → A: The window of the same length right before it, (start − length, start], for
  every window, including "since the latest release" and the windows T-90 adds. A previous window without data
  shows no arrow and says why.
- Q: Which tiles get an arrow, and which direction is better? → A: Up is better for merges, releases and the
  first-round pass; down is better for lead time, the change failure rate, the time to restore, the mean rounds and
  P0/P1 findings per pull request. The cost tiles and the deferred findings get no arrow. Better is drawn in the
  success colour, worse in the destructive colour; the arrow always carries the change value and a word, never
  colour alone; an equal value has no colour.
- Q: How are the priorities of deferred findings shown? → A: The contract reads the findings table of each open
  deferred-findings issue and counts its findings per severity (none when the issue has no table); the Findings
  register shows one priority badge per severity present, with its count ("P3 ×2"): P0 and P1 with the destructive
  tint and no dot, P2 and P3 outlined.
- Q: Which tone does a blocker on Overview get? → A: Every closed gate is destructive (it blocks the stage, a
  merge, a pull request, new work or a specification), except the gate "clarification due", which is a decision to
  take and gets the warning tone. Each blocker has a tone icon and a tinted badge, and no coloured box.
- Q: Does Overview show the decisions that wait for the maintainer? → A: Yes, as one warning row: the proposed ADRs
  and change requests, each count linking to its register filtered on `proposed`.
- Q: How do the registers show `rejected`? → A: Neutral, as T-99 decided: a settled state with nothing to do. A
  tint for a freshly rejected row would need the date of the status change, which neither register holds.
- Q: Where do the sparkline and the progress bar come from? → A: From the organisation's UI catalogue, by its
  procedure: the progress bar and the chart component from the pinned component generator, and a new sparkline
  block built on the chart component; they reach products like every catalogue part. (The maintainer asked which
  form of sparkline is better in the long term and chose the chart component over a hand-drawn block: the design
  system's chart colours already expect it, and products will need real charts.)
- Q: Does the contract change get an ADR? → A: Yes: a proposed ADR (ADR-0115) refines ADR-0097 with the previous
  window, the declared direction of each measure and the per-severity counts of deferred findings. FR-37 does not
  change, so there is no change request.
- Q: Is the change breaking for products (ADR-0074)? → A: No: every part is additive (new catalogue items, new
  contract fields under the same schema 2); the pull request title has no `!` and its description says
  `Not breaking: …`. (Replaced in the plan session below: the chart component's dependency makes it breaking.)

### Session 2026-12-11 (speckit-clarify, the maintainer)

- Q: How does Overview show a collision between open pull requests? → A: As a warning: a warning icon and a warning
  tinted badge with the count, linking to Work. A collision is a risk at the merge, not a block.
- Q: Which series does the lead-time sparkline draw? → A: One point per day of the window: the median lead time of
  that day's merges, with a gap on a day without a merge – the same day axis as the merges sparkline.
- Q: Does a tile's change line also show the previous window's value? → A: Yes, visibly: the arrow, the change,
  the word and the previous value in one line (for example "↑ +3 · better · previously 5").
- Q: Does the decisions row on Overview also count proposed requirements? → A: Yes: proposed ADRs, change requests
  and requirements (FR and NFR), each count linking to its register filtered on `proposed`. This refines the
  grilling answer, which named ADRs and change requests.

### Session 2026-12-11 (speckit-plan, the maintainer)

- Q: Product sync copies the catalogue's files but does not add their npm dependencies to a product's
  `web/package.json`, so a synced chart component would fail the product's type check without recharts. How is
  that handled? → A: The change is breaking (ADR-0074 point 1): the pull request title carries `!`, and the
  description and `docs/runbooks/product-sync.md` give the step a product takes at its sync – add the chart
  component's pinned dependencies to `web/package.json` and install them. This replaces the grilling answer "not
  breaking".

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Overview says what blocks us as an alarm (Priority: P1)

A person opening the dashboard sees in "What blocks us" each closed gate, each pull request whose checks fail, the
collisions and the decisions that wait, each marked as an exception: a tone icon and a tinted badge, red for a
block, amber for a decision to take. The rest of Overview stays calm: the current stage is the one blue badge and
the epic's progress is a grey bar with its count.

**Why this priority**: the review found the blockers looking like ordinary data; Overview is the landing view, and
an alarm nobody notices is no alarm.

**Independent Test**: render Overview with the fixture's closed gates, a failing pull request, a collision and
proposed ADRs, change requests and requirements, in light and dark mode: each blocker has its icon, its tinted badge in the tone
below and its text, the decisions row links to the filtered registers, and nothing else on the page is tinted.

**Acceptance Scenarios**:

1. **Given** a closed gate that blocks the stage, a merge, a pull request, new work or a specification, **When**
   Overview is shown, **Then** the gate has a destructive icon, its ID, a destructive tinted badge "blocks …" and
   its reason.
2. **Given** the closed gate "clarification due", **When** Overview is shown, **Then** it has a warning icon and a
   warning tinted badge.
3. **Given** open pull requests whose checks fail, **When** Overview is shown, **Then** each is one line with a
   destructive "Failing" badge and a link to the pull request with its number and title.
4. **Given** proposed ADRs, change requests or requirements, **When** Overview is shown, **Then** one warning row
   says how many decisions wait, and each count links to Decisions, Changes or Requirements filtered on `proposed`;
   **Given** none, **Then** the row is absent.
5. **Given** nothing blocks and no decision waits, **When** Overview is shown, **Then** it says that nothing blocks,
   with no tint.
6. **Given** a current stage, **When** the stage panel is shown, **Then** the current stage is the primary badge
   and the other stages outline badges; **Given** a current epic, **Then** its progress is a grey bar with "n of m
   done" beside it.

---

### User Story 2 - The registers show what waits and what is retired (Priority: P1)

A person reading Requirements, Decisions or Changes sees at once which rows wait for a decision (proposed, needs
clarification) or are blocked – the only tinted statuses – and which rows are retired: a superseded or deprecated
row's ID is muted and struck. In Findings each deferred-findings issue shows the severities it holds, the urgent
ones tinted.

**Why this priority**: the registers are where the maintainer takes decisions; with every status in the same weight
the proposed ones are lost among the accepted.

**Independent Test**: render each register with the fixture in both modes: only proposed, needs-clarification and
blocked statuses are tinted; superseded and deprecated IDs are muted and struck; Findings shows the per-severity
badges and "–" for an issue without a table.

**Acceptance Scenarios**:

1. **Given** a register row, **When** its status is shown, **Then** its tone follows T-99's state map: `proposed`
   and `needs-clarification` warning (tinted), `blocked` destructive (tinted), accepted and implemented success,
   `rejected`, `superseded` and `deprecated` neutral.
2. **Given** a superseded or deprecated row, **When** its ID is shown, **Then** it is muted and struck through, and
   its status still says why in words.
3. **Given** a deferred-findings issue with findings, **When** Findings is shown, **Then** its severity column has
   one badge per severity present, in order P0 to P3, each with its count; P0 and P1 have the destructive tint and
   no dot, P2 and P3 are outlined.
4. **Given** a deferred-findings issue whose body has no findings table, **When** Findings is shown, **Then** the
   severity column shows "–".

---

### User Story 3 - Delivery says whether each measure got better (Priority: P2)

A person reading Delivery sees under each comparable measure an arrow and the change against the window of the same
length right before it, green when the measure got better and red when it got worse by that measure's own
direction (a shorter lead time is better), and the change said in words. The merges and lead time tiles also carry
a grey sparkline of the window's days. The review verdicts in the merged table and on the execution card are status
badges with a dot.

**Why this priority**: the review asked for the trend; a number alone does not say whether the factory improves.

**Independent Test**: render Delivery with a fixture whose windows carry previous values better, worse, equal and
missing: each tile shows the right arrow, colour, change and word, or the reason for no comparison; the two
sparklines are drawn and hidden from screen readers; the verdicts are badges.

**Acceptance Scenarios**:

1. **Given** a measure whose direction is "up is better" and a larger value than the previous window's, **When** its
   tile is shown, **Then** it has an up arrow in the success colour, the change, the word "better" and the previous
   value.
2. **Given** a measure whose direction is "down is better" (lead time) and a larger value than before, **When** its
   tile is shown, **Then** it has an up arrow in the destructive colour, the change and the word "worse".
3. **Given** an equal value, **When** the tile is shown, **Then** it says "no change" without colour.
4. **Given** a previous window without a value (no sample, unavailable source, no start), **When** the tile is
   shown, **Then** it has no arrow and says why it cannot compare.
5. **Given** the cost tiles and the deferred findings tile, **When** they are shown, **Then** they have no arrow.
6. **Given** a window with merged pull requests, **When** the merges and lead time tiles are shown, **Then** each
   has a grey sparkline: merges per day, and the median lead time of each day's merges with gaps on days without a
   merge; the table of merged pull requests below stays the text view of the same data.
7. **Given** a merged pull request with a review, **When** the merged table or its execution card is shown,
   **Then** its verdict is a status badge whose dot follows the state map, with the round number.

---

### User Story 4 - Products get the progress bar, the chart and the sparkline (Priority: P2)

A product's developer finds a progress bar, a chart component and a sparkline block in the catalogue, described in
its index for agents and shown in the catalogue showcase, so a product needs none of its own. A product's
maintainer who syncs the release reads in its notes which dependencies to add.

**Why this priority**: the dashboard needs them now, and the maintainer chose the catalogue so products share them.

**Independent Test**: initialise a product with the template smoke: the three items are installed, the showcase
shows them in both modes and passes the accessibility scan, and the template's checks pass.

**Acceptance Scenarios**:

1. **Given** a new product, **When** it is initialised, **Then** it receives the progress bar, the chart component
   and the sparkline block with their entries in the catalogue index.
2. **Given** the catalogue showcase, **When** it is opened in light and dark mode, **Then** it shows a progress bar
   and a sparkline, and passes the accessibility scan.
3. **Given** the sparkline block, **When** it is drawn, **Then** it is a grey line in the organisation's colours,
   without axes, grid or tooltip, hidden from screen readers, and draws gaps for missing values.
4. **Given** an existing product, **When** it syncs the release, **Then** the release notes and the product-sync
   runbook say which npm dependencies to add to `web/package.json`, and with them its checks pass.

---

### User Story 5 - The Graph shows planned work as calm (Priority: P3)

A person reading the Graph sees planned and draft items with a neutral ring and every type as a grey shape; only
blocked, failing and awaiting-decision nodes carry a red or amber ring.

**Why this priority**: T-99 already remaps the tones; this story verifies the result and updates the visual states.

**Independent Test**: open the Graph around a planned item in both modes: its ring is neutral, the legend says so,
the type shapes are grey.

**Acceptance Scenarios**:

1. **Given** a planned or draft node, **When** the Graph is drawn, **Then** its ring is neutral.
2. **Given** the legend, **When** it is read, **Then** the warning entry says "awaiting a decision or clarification"
   and the neutral one includes planned and draft.

### Edge Cases

- A window without a start (no release tag) has no measures and no previous window; Delivery shows only its alert,
  as today.
- The previous window can reach before the oldest data GitHub returns (the newest pull requests only): its medians
  carry their own sample size, and a previous value with no sample gives "no comparison", never an arrow from 0.
- The "since the latest release" window shows the release tag instead of a count of releases: its releases tile
  has no arrow.
- A change of a share (change failure rate, first-round pass) is shown in percentage points; a change of a median in
  its duration; a change of a count or a mean as a number.
- A deferred-findings issue may hold rows that are not findings, or a malformed table: only rows with a severity of
  P0 to P3 count; an issue with no such row gets no counts.
- Overview's decisions row counts ADRs, change requests and requirements whose status is exactly `proposed`; a
  count of zero is left out of the row.
- A collision between open pull requests is not a closed gate: it is a warning (a risk at the merge), never
  destructive.
- A tinted badge, an arrow or a sparkline must never be the only carrier of meaning: each has a word or the value
  beside it (aesthetic rule E10).
- The sparkline of a window with one day or no merges draws nothing rather than a misleading line.
- An item's state may be computed rather than copied from its roadmap row (US-55 #622 adds `in-review` and moves the
  row's state to its own field): every tone and alarm here takes the state through the state map, where
  `in-review` is info, and none assumes the state comes from the roadmap row.

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: Overview MUST show each closed gate with a tone icon, its ID, a tinted status badge "blocks …" and its
  reason; the tone MUST be destructive except for the gate "clarification due", which MUST be warning.
- **FR-002**: Overview MUST show each open pull request whose checks fail as one line with a destructive "Failing"
  badge and a link to the pull request.
- **FR-003**: Overview MUST show one warning row with the counts of proposed ADRs, change requests and requirements
  when any is not zero, each count linking to its register filtered on `proposed`.
- **FR-004**: Overview MUST NOT draw a coloured box around the blockers; the collisions between open pull requests
  MUST be one line with a warning icon and a warning tinted badge with their count, linking to Work.
- **FR-005**: Overview MUST show the current epic's progress as a grey progress bar with its "n of m done" text, and
  the current stage as the only primary badge.
- **FR-006**: The registers MUST take status tones from T-99's state map, so only `proposed`,
  `needs-clarification` and `blocked` are tinted, and `rejected` is neutral.
- **FR-007**: The registers MUST show the ID of a superseded or deprecated row muted and struck through.
- **FR-008**: The dashboard contract MUST write, for each open deferred-findings issue, its count of findings per
  severity P0 to P3 read from the findings table of its body, or none when the body has no finding row.
- **FR-009**: The Findings register MUST show a severity column with one priority badge per severity present and
  its count, P0 to P3 in order, and "–" for an issue without counts.
- **FR-010**: The dashboard contract MUST write, for each delivery window with a start, a previous window of the
  same length ending at the window's start, with the same measures computed by the same definitions (ADR-0097); a
  window without a start has no previous window.
- **FR-011**: Each Delivery tile for merges, releases (except in the "since the latest release" window), lead time,
  change failure rate, time to restore, first-round pass, mean rounds and P0/P1 findings per pull request MUST show
  the change against the previous window in one line: an arrow by the sign of the change, the change value, a word
  and the previous value; the word
  and colour MUST follow the measure's declared direction (better in the success colour, worse in the destructive
  colour, no change without colour).
- **FR-012**: A tile MUST show no arrow and say why when the current or the previous value is missing, unknown or
  has no sample; the cost tiles and the deferred findings tile MUST show no arrow.
- **FR-013**: The merges and lead time tiles MUST show a grey sparkline of the window's days, computed by the page
  from the window's merged pull requests: merges per day, and the median lead time of each day's merges with gaps
  on days without one; the sparkline MUST be hidden from screen readers.
- **FR-014**: The review verdicts in Delivery's merged table and on the execution card MUST be status badges whose
  tone follows the state map, with the round number.
- **FR-015**: The Graph MUST draw node rings by the state map (planned and draft neutral) and the types as grey
  shapes, and its legend MUST describe the tones in English and Polish.
- **FR-016**: The catalogue MUST offer a progress bar and a chart component from the pinned component generator and
  a sparkline block built on the chart component, each with a registry entry an agent can choose by, its pinned
  dependencies, the showcase states and tests, by the catalogue's procedure.
- **FR-017**: The contract schema, its type definitions and the collector's tests MUST describe and cover the
  previous windows and the per-severity counts; the change MUST stay schema 2.
- **FR-018**: A proposed ADR MUST refine ADR-0097 with the previous window, each measure's declared direction and
  the per-severity counts of deferred findings.
- **FR-019**: Every new text MUST exist in English and Polish.
- **FR-020**: The dashboard's visual baselines and e2e states MUST be updated in light and dark mode for Overview,
  the registers, Delivery, the execution card and the Graph; every page MUST pass the accessibility scan.
- **FR-021**: The pull request title MUST carry `!`, and its description and `docs/runbooks/product-sync.md` MUST
  say which npm dependencies a product adds to `web/package.json` at its sync, and that it installs them.

### Key Entities

- **Blocker**: something Overview lists as an exception – a closed gate, a failing pull request, a collision or the
  waiting decisions – with its tone, icon, label and link.
- **Previous window**: the window of the same length right before a delivery window, with the same measures.
- **Measure direction**: for each comparable Delivery measure, whether up or down is better.
- **Severity counts**: the number of findings per severity P0 to P3 in one deferred-findings issue.
- **Sparkline series**: one value per day of a window (merges, median lead time), drawn as a grey line.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: A typical screen of the dashboard (Overview, a register, Delivery, the Graph) shows at most two hues
  besides grey, and tints only exceptions.
- **SC-002**: The accessibility scan reports 0 violations on every changed page and on the catalogue showcase, in
  both modes.
- **SC-003**: 0 statuses, arrows or blockers are told by colour alone: each has a word, a label or a value.
- **SC-004**: For each comparable measure, the arrow's colour matches its declared direction in 100 % of the tested
  cases (better, worse, equal, missing).
- **SC-005**: A person finds what blocks the work and how many decisions wait in one look at Overview, without
  opening another page.

## Assumptions

- T-99 (#642) and T-95 (#620) are merged first: this change uses T-99's tinted status badge, priority badge, state
  map and legend, and leaves T-95's Work page and owner columns as they are.
- The page may count merges per day and median lead time per day from the window's merged pull requests for the
  sparkline: it draws the contract's own records, as the issue allows; every number shown as a value still comes
  computed from the contract.
- The days of a sparkline are the 24-hour periods that end at the window's end (the snapshot's time), oldest first;
  calendar days would cut the window's first and last day short, since a window ends at the snapshot's time.
- The change of a median and of a share is shown with the units of the value; the word is "better", "worse" or "no
  change".
- The measure directions are declared once in the dashboard's domain code and recorded in the ADR; the contract
  carries values, not directions.
- T-90 (#577) adds windows; each window it adds gets its previous window without a change here.
- The Plan page (US-55) and the Work page (T-95) are not changed.

## Sources *(mandatory)*

**Jira**: –

| Source | Reference | Used for |
|---|---|---|
| #643 | issue body, 2026-12-11 | the scope and "done when" |
| T-100 | `docs/roadmap.md`, E9 (#534) | the item, its order after T-99 |
| #642 | spec `specs/642-blue-primary-colour-budget`, PR #663 | the colour budget, the tinted badges, the state map |
| #620 | spec `specs/620-owning-item-filters`, PR #659 | the files T-95 owns (Work page, owner columns) |
| #577 | issue body | the windows T-90 adds and owns |
| FR-33 | `docs/requirements/requirements.md` | Overview, the registers and their states |
| FR-34 | `docs/requirements/requirements.md` | the Graph and its node states |
| FR-37 | `docs/requirements/requirements.md` | the Delivery aggregates and the execution card |
| ADR-0036 | accepted, rule E10 | status never by colour alone, one accent per screen |
| ADR-0062 | accepted | the dashboard and its contract |
| ADR-0097 | accepted | the delivery metrics computed by the contract |
| ADR-0074 | accepted, point 1 | why the change is breaking for products (a new npm dependency) |
