# Feature Specification: Plan shows every open item by its live state, the horizon only a filter (#687)

**Feature Branch**: `feat/687-plan-board-by-state`

**Created**: 2026-12-12

**Status**: Draft

**Input**: User Story US-59 #687 (E9). On 2026-12-12 Jira showed T-100 In Progress while Plan's default tab (horizon
Now) showed nothing in progress. Plan filtered by the roadmap horizon, and core's horizons were stale (fixed by #691).
The maintainer asked for a section that shows status the way Jira does, in the CI snapshot too, so that Plan never
shows nothing in progress while work goes on. Plan becomes a board of every open item by its live state (the shared
rule of US-55, ADR-0117), whatever its horizon; the horizon is only a filter. Overview stops reading the horizon too.

## Clarifications

### Session 2026-12-12 (af-grilling with the maintainer; mockups on core's data)

- Q: Plan's columns? → A: Five: To do (`planned`, `needs-clarification`, `deferred`), Defined (`ready`), In progress,
  In review, Done.
- Q: Which items? → A: Every roadmap item that is not done and every open Bug or Task without a roadmap row, whatever
  its horizon. Epics are not cards.
- Q: Where does an open Bug or Task without a row and without signals go? → A: Defined, by the shared rule
  (ADR-0117), as in Jira.
- Q: What about the "Deferred review findings of #…" Tasks? → A: They are hidden, with their count and a link to the
  Findings register.
- Q: Layout? → A: Flat, sorted by epic (roadmap order), then by row order, with an epic label on each card. No
  swimlanes: they would duplicate the Roadmap page (US-56).
- Q: Filters? → A: Epic, horizon and type, in the URL. The horizon toggle and the "Current epics" strip go.
- Q: What does the Done column show? → A: A period chosen in its header, kept in the URL: since the latest release
  (the default), since a chosen release, the last 7 days, the last 30 days.
- Q: Where does the release data come from? → A: The dashboard document gets the list of releases with their dates
  and, for each merged pull request, the first release that contains it. Containment is used, not dates, because the
  `v0.3.x` line was released beside `develop`. This is an additive change of the contract of ADR-0062 (schema 2),
  with no new ADR. US-56 reuses it for its release markers.
- Q: What does Overview show? → A: One panel, "Epics and items", replaces the Epic row, the stage progress and the
  Ready list; the stage, the gate and "Done when" stay. The panel lists every epic with a progress bar (done of all
  its items, without dropped and deferred ones) and has an epic-state filter in the URL: In progress (the default),
  Planned, Done, All. A click expands an epic's items with their states, done epics included. "Open on Plan" opens
  the board filtered by that epic.
- Q: What does a card show of its `after:` items? → A: "Waits for X (state)" only while a predecessor is not done,
  with a dashed card border. The "After:" line goes.
- Q: Does the Done column show Bugs and Tasks without a row closed in the period? → A: Yes, when a merged pull
  request that cites the issue falls in the period, as in Jira; the deferred-findings Tasks stay hidden.

### Session 2026-12-12 (speckit-clarify)

- Q: In which order does the Done column show its cards? → A: The newest merge first; the other columns keep the
  epic and row order.

## User Scenarios & Testing *(mandatory)*

### User Story 1 - See every open item by its live state (Priority: P1)

The maintainer opens Plan, on the local dashboard or the published snapshot, and sees every open item in the column
of its live state, whatever its roadmap horizon: what is claimed or has a work branch under In progress, what has an
open pull request under In review.

**Why this priority**: This is the defect that started the work: work in progress disappeared from Plan's default
view.

**Independent Test**: Render Plan on core's document of 2026-12-12 with no filter: US-56 (claimed, horizon Now) is
under In progress, and an item of Later with an open pull request is under In review.

**Acceptance Scenarios**:

1. **Given** an item of horizon Later that is claimed, **When** Plan opens with no filter, **Then** its card is under
   In progress.
2. **Given** items of Now, Next and Later that are not done, **When** Plan opens, **Then** each has a card in the
   column of its state, and no horizon toggle is shown.
3. **Given** a row `needs-clarification` and a row `deferred`, **When** Plan opens, **Then** both are under To do and
   each card names its state.
4. **Given** a row `ready`, **When** Plan opens, **Then** it is under Defined.
5. **Given** an open Bug without a row and without signals, **When** Plan opens, **Then** it is under Defined.
6. **Given** open "Deferred review findings of #…" Tasks, **When** Plan opens, **Then** none has a card, and the
   board says how many are hidden, with a link to the Findings register.
7. **Given** an epic row, **When** Plan opens, **Then** it has no card; the "Current epics" strip is gone.

---

### User Story 2 - Narrow the board by epic, horizon and type (Priority: P1)

The maintainer narrows the board to one epic, a horizon or a type, and shares the view by its URL.

**Why this priority**: With every open item on one board, a filter is how the maintainer looks at one part of the
plan; the horizon survives only as a filter.

**Independent Test**: Open Plan with the epic filter E6 in the URL: only E6's items show, in their columns.

**Acceptance Scenarios**:

1. **Given** the epic filter E8, **When** Plan renders, **Then** only E8's items and the Bugs and Tasks owned by E8
   show.
2. **Given** the horizon filter Next, **When** Plan renders, **Then** only items whose row stands in Next show, and the
   rowless Bugs and Tasks of Next's epics.
3. **Given** the type filter Bug, **When** Plan renders, **Then** only Bug cards show.
4. **Given** a filter chosen, **When** the page reloads or the URL is shared, **Then** the same filter applies.
5. **Given** an unknown filter value in the URL, **When** Plan renders, **Then** it falls back to no filter.

---

### User Story 3 - Choose the period of the Done column (Priority: P2)

The maintainer sees what was finished since the latest release, and can switch the Done column to a chosen release,
the last 7 days or the last 30 days.

**Why this priority**: Without a period, the Done column would hold every finished item (about 140 rows); the
period keeps it to recent work, as Jira's board does after a release.

**Independent Test**: On core's document after `v0.4.1`, the Done column holds the items whose pull requests merged
after `v0.4.1`; switching to `v0.4.0` adds those released in `v0.4.1`.

**Acceptance Scenarios**:

1. **Given** no period in the URL, **When** Plan opens, **Then** the Done column shows the items whose merge is in no
   release yet, and its header names the latest release.
2. **Given** the period "since `v0.4.0`", **When** Plan renders, **Then** the Done column shows the items whose merge
   `v0.4.0` does not contain.
3. **Given** the period "7 days", **When** Plan renders, **Then** the Done column shows the items merged in the last
   7 days of the document's time.
4. **Given** a repository without a release tag, **When** Plan opens, **Then** the period "since the latest release"
   is not offered and the default is 30 days.

---

### User Story 4 - See what waits for what on a card (Priority: P2)

A card that cannot start because a predecessor is not done says so, and nothing else about its predecessors.

**Why this priority**: The full "After:" list is noise once its items are done; what blocks the item is what matters.

**Independent Test**: US-23 (after US-05 done and US-24 planned) shows "Waits for US-24 (planned)" with a dashed
border; T-101 (after T-99 done) shows nothing about its predecessors.

**Acceptance Scenarios**:

1. **Given** an item in To do or Defined with an `after:` item that is not done, **When** its card renders, **Then**
   it shows "Waits for" each such item with its state, and the card's border is dashed; a card already in progress,
   in review or done shows neither.
2. **Given** an item whose `after:` items are all done, **When** its card renders, **Then** it shows no predecessor.
3. **Given** a predecessor that is `dropped`, **When** the card renders, **Then** it still waits for it (the roadmap
   format requires `done`).

---

### User Story 5 - Overview shows the epics and their items (Priority: P2)

The maintainer opens Overview and sees the epics in progress with their progress, can switch to planned, done or all
epics, and expands an epic to see its items with their states.

**Why this priority**: Overview read the horizon Now in three places and named a done epic while three others were
in progress.

**Independent Test**: On core's document, Overview lists E9, E6 and E8 with their progress by default; the filter Done
lists E1 to E4 and E7, and expanding E7 lists its 30 items as done.

**Acceptance Scenarios**:

1. **Given** epics in progress, **When** Overview opens, **Then** the panel lists them in roadmap order, each with
   its progress (done of all its items, without dropped and deferred ones).
2. **Given** the filter All, **When** the panel renders, **Then** every epic shows, and the URL keeps the filter.
3. **Given** a done epic, **When** the maintainer expands it, **Then** its items show with their states.
4. **Given** an epic, **When** the maintainer follows "Open on Plan", **Then** Plan opens filtered by that epic.
5. **Given** Overview, **When** it renders, **Then** the stage, the gate and "Done when" still show, and the Epic row,
   the stage progress and the Ready list do not.

---

### Edge Cases

- An item done by the live layer after the snapshot (its pull request merged since) has no release data: it shows in
  Done for the default period and for the day windows, as merged now.
- A done item whose merge the history does not name (no merged pull request cites its issue) shows in no period.
- An epic without items shows a progress of 0 of 0 without a bar, and "No items" when expanded.
- A rowless Bug or Task whose epic is unknown shows the label "No epic" and sorts last.
- A Bug or Task without a row that closed in the chosen period shows in the Done column when a merged pull request
  that cites it falls in the period; one closed without a merge shows in no period.
- Every column can be empty; the Defined column is empty on core until T-105 makes grilling set `ready`.
- At 375 px the columns stack in the order To do, Defined, In progress, In review, Done.

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: Plan MUST show five columns: To do (`planned`, `needs-clarification`, `deferred`), Defined (`ready`),
  In progress, In review, Done (`done`, `dropped`), by each item's computed state (ADR-0117).
- **FR-002**: Plan MUST show every roadmap item that is not an epic and not done, and every open Bug or Task without a
  roadmap row, whatever its horizon; in the Done column also the done items and the closed rowless Bugs and Tasks
  whose merge falls in the period (FR-006).
- **FR-003**: Plan MUST NOT give a card to an open "Deferred review findings of #…" Task. It MUST say how many it hides
  and link to the Findings register.
- **FR-004**: Plan MUST sort the cards of each column but Done by their epic in roadmap order, then by row order
  (rowless issues after the rows of their epic, by number), and the Done column by its merge, the newest first; each
  card shows its epic.
- **FR-005**: Plan MUST offer the filters epic, horizon and type, kept in the URL with defaults of no filter. A rowless
  issue belongs to its owning epic (spec 620) and to that epic's horizon. The horizon toggle and the "Current epics"
  strip MUST go.
- **FR-006**: The Done column MUST show the items whose merge falls in the chosen period, chosen in its header and kept
  in the URL: since the latest release (default), since a chosen release, the last 7 days, the last 30 days. Without a
  release tag the default is 30 days.
- **FR-007**: The dashboard document MUST list the repository's release tags with their dates, and MUST give each
  merged pull request the first release (by date) that contains its merge commit, or none. The change is additive in
  schema 2.
- **FR-008**: A card in To do or Defined MUST show "Waits for" each `after:` item that is not done, with that item's
  state, and then a dashed border; it MUST NOT list predecessors that are done. A card that has started (in progress,
  in review, done) waits for nothing (review round 1, R1-12).
- **FR-009**: Overview MUST replace its Epic row, its stage progress and its Ready list with one panel that lists the
  epics with their progress, filtered by the epic's state (In progress by default, Planned, Done, All; in the URL);
  each epic MUST expand to its items with their states and link to Plan filtered by it.
- **FR-010**: An epic's progress MUST count its items' computed states, without dropped and deferred items.
- **FR-011**: The live layer (ADR-0084, ADR-0117) MUST keep working: a refresh recomputes every card's state and moves
  it between columns without a reload.
- **FR-012**: Plan and Overview MUST NOT read the roadmap horizon to decide what is current.

### Key Entities

- **Release**: a `v*` tag with the date of its commit.
- **Merged change**: a merged pull request with its issue, its date and the first release that contains it.
- **Board card**: a roadmap item or a rowless Bug or Task, with its computed state, its epic, its horizon and what it
  waits for.
- **Epic progress**: an epic's done items of its counted items.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: On every published snapshot, every item that the tracker shows In Progress or In Review is on Plan's
  default view in the same column (0 misses on core's document of 2026-12-12).
- **SC-002**: Plan's default view on core holds every open roadmap item that is not an epic, and no
  deferred-findings Task.
- **SC-003**: The Done column's default holds only work since the latest release (the items merged after `v0.4.1` on
  core on 2026-12-12, against about 140 done rows).
- **SC-004**: The maintainer reaches one epic's board from Overview in one click.

## Assumptions

- The live state of US-55 (`scripts/item_state.py`, ADR-0117) and the owning epic of spec 620 stay as they are.
- An item's merge is the latest merged pull request whose subject cites its issue.
- The pages use only catalogue components and tokens, so T-104's restyle reaches them unchanged.
- CR-033 records the change of FR-33 (Plan by state, the Done period, Overview's epics); it stays proposed.

## Sources *(mandatory)*

**Jira**: –

| Source | Reference | Used for |
|---|---|---|
| #687 | issue body, 2026-12-12 | scope and acceptance |
| FR-33 | accepted | the dashboard: overview and plan |
| ADR-0062 | accepted | the `dashboard.json` contract, schema 2 |
| ADR-0084 | accepted | the live source of the published dashboard |
| ADR-0117 | accepted | one state rule for the tracker and the dashboard |
| ADR-0113 | accepted | the colour budget: a tint only for exceptions |
| CR-033 | proposed with this change | the amendment of FR-33 |
| US-55 | docs/roadmap.md, spec 622 | the computed states, the rowless cards |
| #620 | spec 620 | the owning item and epic of issues |
| US-59 | docs/roadmap.md | the roadmap row |
