# Feature Specification: Short-table selection with a maximum number of rows

**Feature Branch**: `feat/151-short-table-selection`

**Created**: 2026-12-07

**Status**: Draft

**Input**: Issue #151 (type feat, roadmap US-11): "Data table: short-table selection with a
maximum number of rows". UX-TABLE-01 requires every list of records to use the data-table
block, but the block offers row selection only with bulk actions, search and paging in the URL,
and without a limit on the number of selected rows. A short table where the user ticks a fixed
number of rows for an action that navigates (pilot: formula-maker US-06, the "Wersje" table of
2–6 versions of one formula, tick two, "Porównaj" opens a comparison page) has no compliant
option; its review finding R1-9 (P1, UX-TABLE-01) was overridden by the maintainer. Cited:
FR-20; ADR-0031, ADR-0032, ADR-0036, ADR-0053; UX-TABLE-01, UX-TABLE-02, UX-TABLE-06,
UX-TABLE-07, UX-ACT-04, UX-ACT-05, UX-STATE-01..04 (`design/UX.md`).

## Clarifications

### Session 2026-12-07 (maintainer, feature grilling before specify)

- Q: Block option or a threshold in the rules? → A: Block option. A short mode of the data
  table for short lists (at most 25 rows of one parent record), with no search, filters or
  paging. UX-TABLE-02 is clarified so that the short mode is not paged; UX-TABLE-01 stays
  (lists use the data-table block).
- Q: API shape? → A: A third variant of the data table's properties, `mode: "short"`, beside
  `client` and `server`: `data`, `columns`, `getRowId`, `rowLabel`, `label`, `empty`,
  `error` / `onRetry`, optional `selection`; no `search`, `filters`, URL state, toolbar or
  pagination.
- Q: What happens at the maximum? → A: The unticked checkboxes are disabled, and the reason and
  a count are visible next to the action (UX-ACT-05, for example "Select 2 · 2 of 2 selected");
  the short mode has no "select all" checkbox.
- Q: Form of the action? → A: A link: `action: { label, icon?, min?, href: (rows) => path }`,
  rendered as a link that looks like a button above the table (UX-ACT-04); while the number of
  ticked rows is outside [min, max] a disabled button with its reason visible nearby
  (UX-ACT-05).
- Q: Sorting? → A: Yes, in local state (not the URL), by one column, ascending first
  (UX-TABLE-07).
- Q: How is the 25-row limit enforced? → A: An exported constant `SHORT_MODE_LIMIT = 25`,
  documented on the property and in UX-TABLE-02; above it an error in the browser console in
  development (like the client-mode limit: a rule, not cutting data); the `ui` review checks it.
- Q: Is selection required in short mode? → A: Optional; without it a short read-only list (no
  toolbar, no paging) is also compliant.
- Q: Scope of the action? → A: Only `href` (navigation). Bulk actions reported by a toast stay
  in client and server mode (bulk action bar).
- Q: In which order are the rows passed to `href`? → A: In table order (as displayed, after
  sorting).
- Q: Defaults of min and max? → A: `selection: { max, action: { min? } }`: `max` is required,
  `min` defaults to 1. The hint says "Select 2" when min = max, otherwise "Select 1 to 3".
- Derived (feature-scoped): a sort keeps the selection in short mode – every row stays visible,
  so UX-TABLE-06 ("act only on visible selections") holds; the wording of UX-TABLE-06 is
  clarified accordingly.

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Tick a fixed number of rows and open the action (Priority: P1)

A user looks at a short list of records that belong to one parent record (for example the
versions of one formula), ticks the rows the action needs (for example two versions) and opens
the action (for example "Compare"), which takes them to a page about exactly those rows. The
table never lets them tick more rows than the action takes, and always says how many they must
tick and how many they have ticked.

**Why this priority**: It is the pilot's case and the reason for the issue: without it a
product must override UX-TABLE-01 or build the table from primitives.

**Independent Test**: Render a short table of four rows with a selection of at most two rows
and an action that needs two; tick two rows, see the other checkboxes disabled and the hint
with the count, open the action and land on the page built from the two rows in table order.

**Acceptance Scenarios**:

1. **Given** a short table with selection (max 2, min 2) and no ticked row, **When** it is
   shown, **Then** the action is a disabled button and the text next to it says
   "Select 2 · 0 of 2 selected".
2. **Given** one ticked row, **When** the user ticks a second row, **Then** the action becomes
   a link, every unticked checkbox is disabled, and the text says "Select 2 · 2 of 2 selected".
3. **Given** two ticked rows, **When** the user unticks one, **Then** the unticked checkboxes
   are enabled again and the action is a disabled button again.
4. **Given** two ticked rows and the table sorted by a column, **When** the user opens the
   action, **Then** they land on the path the product built from the two rows in the order the
   table displays them.
5. **Given** a selection with max 3 and min 1, **When** the table is shown, **Then** the hint
   says "Select 1 to 3", and the action is a link as soon as one row is ticked.
6. **Given** the Polish dictionary, **When** the table is shown, **Then** the hint, the count
   and every accessible name of the selection are in Polish.

---

### User Story 2 - A short read-only list without search or paging (Priority: P2)

A user looks at a short list of records of one parent record that offers no action: they see
every row at once, can sort it by a column, and see the usual states while it loads, when it
fails and when it is empty – without a search field, filters, view options or a page footer
that would add nothing to a few rows.

**Why this priority**: The same mode serves short lists without selection; it removes the
reason to build such lists from primitives, but no pilot screen waits for it.

**Independent Test**: Render a short table without selection; it shows every row, no search,
filter, view options or pagination; a column header sorts it ascending first without changing
the address; loading, error with retry and empty states appear.

**Acceptance Scenarios**:

1. **Given** a short table without selection, **When** it is shown, **Then** it has no toolbar,
   no checkbox column and no footer with a row count or pages.
2. **Given** a short table, **When** the user sorts by a column, **Then** it sorts ascending
   first, then descending, announces the order on the column header, and the address of the
   page does not change.
3. **Given** a short table whose data is still loading, **When** it is shown, **Then** it shows
   skeleton rows in the shape of the table, announced once; **Given** a failed load, **Then** it
   says that the data could not be loaded (without mentioning search or filters) and offers a
   retry; **Given** no rows, **Then** it shows the product's empty state.

---

### User Story 3 - Product builders find the rule, the limit and the example (Priority: P3)

A product developer or agent building a short list reads in the UX standard when the short mode
is allowed, finds the mode in the catalogue's index and sees it in the catalogue showcase, and
is told in development when a short table holds more rows than the limit.

**Why this priority**: It keeps the mode from becoming a way around paging for long lists and
makes it discoverable; the mode works without it.

**Independent Test**: The UX standard's table rules name the short mode and its limit, the
design-rules test passes, the showcase shows a short table at rest and at the maximum in light
and dark mode with approved baselines, and a short table of 26 rows reports an error in the
development console while still showing all 26 rows.

**Acceptance Scenarios**:

1. **Given** the UX standard, **When** a reader looks up UX-TABLE-02, **Then** it says that a
   short list of at most 25 rows of one parent record may use the short mode, which is not
   paged, and every check it names exists.
2. **Given** a short table with 26 rows in development, **When** it is shown, **Then** the
   console reports that the short mode is limited to 25 rows, and all 26 rows are shown.
3. **Given** the catalogue showcase, **When** the end-to-end test runs, **Then** it checks the
   short table at rest and with a selection at the maximum, both pass the accessibility scan in
   light and dark mode and match their baselines.

---

### Edge Cases

- The data changes while rows are ticked (a row is removed): a ticked row that is no longer in
  the data no longer counts and is not passed to the action.
- `max` of 1: ticking one row disables the others; the hint says "Select 1".
- `min` greater than `max`, or `max` below 1: a programming error, reported in the development
  console; the table treats `min` as at most `max` and `max` as at least 1.
- Fewer rows than `min` (for example one version when two are needed): the action stays a
  disabled button and the hint explains why; no error.
- The data is still loading or failed: no row can be ticked; the action is a disabled button.
- Keyboard users: a disabled checkbox is skipped by Tab; the hint is the accessible description
  of the disabled controls, so a screen reader hears why.
- A short table and a paged table on the same page: the short table writes nothing to the
  address, so it does not disturb the paged table's state.

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: The data-table block MUST offer a short mode, chosen like the client and server
  modes, that shows every row of the given data with the same column helpers, and no search,
  filters, view options, address state, page footer or bulk action bar.
- **FR-002**: The short mode MUST sort by one column at a time from the column header,
  ascending first, announced on the header, in the table's own state (not the address).
- **FR-003**: The short mode MUST show the loading, error-with-retry and empty states of the UX
  standard; its error text MUST NOT mention search or filters.
- **FR-004**: A short table MAY offer selection with a required maximum number of rows and
  exactly one action with a label, an optional icon, an optional minimum (default 1) and a
  function that builds the path to open from the ticked rows.
- **FR-005**: When the maximum number of rows is ticked, every unticked checkbox MUST be
  disabled; the short mode MUST NOT offer a "select all" checkbox.
- **FR-006**: The action MUST be a link (shown as a button) while the number of ticked rows is
  within [min, max], and otherwise a disabled button; next to it the table MUST show a hint
  ("Select N" when min equals max, otherwise "Select MIN to MAX") and the count ("N of MAX
  selected"), which is also the accessible description of the disabled controls.
- **FR-007**: The rows passed to the action MUST be the ticked rows present in the data, in the
  order the table displays them; a sort MUST keep the selection.
- **FR-008**: The block MUST export the limit of the short mode (25 rows) and document it on
  the data property; above it the block MUST report an error in the development console and
  still show every row.
- **FR-009**: Every new visible or accessible text MUST come from the block dictionaries, in
  English and Polish.
- **FR-010**: The UX standard MUST say in UX-TABLE-02 that a short list of at most 25 rows of
  one parent record may use the short mode, which is not paged, and in UX-TABLE-06 that a sort
  keeps the selection of a short table; the rules this mode implements (UX-TABLE-01, -02, -06,
  -07, UX-ACT-04, -05) MUST name it under "Implemented by" and its tests under "Checked by".
- **FR-011**: The catalogue's index MUST describe the short mode, and the catalogue showcase
  MUST show a short table with a selection at rest and at the maximum, with baselines in light
  and dark mode.

### Key Entities

- **Short table**: a list of at most 25 records of one parent record, shown whole, with optional
  selection.
- **Selection of a short table**: the ticked rows (by row identity), the maximum, and one
  action.
- **Short-table action**: a label, an optional icon, a minimum (default 1) and the rule that
  turns the ticked rows into the path to open.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: A product can build the pilot's "tick two versions, then compare" table from the
  catalogue alone, without a rule override and without primitives: shown in the showcase and
  covered by the block's tests.
- **SC-002**: In every tested state, the number of rows a user can tick never exceeds the
  maximum, and the action never opens with fewer than the minimum.
- **SC-003**: The block tests cover each acceptance scenario of User Stories 1–3 that a unit
  test can check (in English, and the hint and count in Polish).
- **SC-004**: The two new showcase states pass the accessibility scan with no violation in
  light and dark mode, and their four baselines are approved in the pull request.
- **SC-005**: The design-rules test, every check in `AGENTS.md` that the change touches, Init
  smoke and Template smoke pass; the `ui` review finds no P0 or P1.

## Assumptions

- The pilot table (formula-maker US-06) adopts the short mode after the next core release by
  product sync; that adoption is not part of this item.
- Non-navigating actions in the short mode and a short-table threshold for server mode are out
  of scope (follow-ups).
- The 25-row limit is a rule for builders, not a cut of the data: like the client-mode limit
  (UX-TABLE-05), it is documented and reviewed; the development error is an extra help.
- The reference application of the template gets no short table: none of its screens is a
  short list of one parent record (decided in the plan).
- New baselines come from a CI run of the branch (ADR-0053); a push of the work branch needs
  the maintainer's yes.

## Sources *(mandatory)*

| Source | Reference | Used for |
|---|---|---|
| #151 | issue body, 2026-12-07 | the problem, the pilot evidence and the done criterion |
| US-11 | `docs/roadmap.md`, ready | the roadmap item of this work |
| FR-20 | `docs/requirements/requirements.md`, accepted | products use only the core UI catalogue |
| ADR-0031 | accepted | the catalogue is owned by core |
| ADR-0032 | accepted | the visual foundation the block uses |
| ADR-0036 | accepted | the data-table block, the dictionaries and the UX standard |
| ADR-0053 | accepted 2026-12-04 | baselines rendered in CI before the review |
| `design/UX.md` | UX-TABLE-01, -02, -06, -07, UX-ACT-04, -05, UX-STATE-01..04 at `4e250c0` | the rules the mode implements and clarifies |
| formula-maker US-06 | AdamixD/ai-factory-formula-maker#29, PR #33, review R1-9 (2026-12-04) | the pilot table and the overridden finding |
