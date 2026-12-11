# Feature Specification: Delivery windows of 1 and 7 days (#577)

**Feature Branch**: `feat/577-delivery-windows`

**Created**: 2026-12-11

**Status**: Draft

**Input**: Task T-90 (#577, epic E9 #534, v0.5.0). The maintainer's dashboard feedback of 2026-12-11:
Delivery's window selector offers "Since the latest release", "1 day", "7 days", "30 days" and
"90 days". Each new window has start = the document's generation time − 1 or 7 days and every measure
of the other windows, each median with its sample size; a 1-day window with 2 merges shows "2", not
"14 / week"; `?window=1d` and `?window=7d` restore the selection and an unknown value falls back to
the release window. A change request on FR-37 first (FR-37 amended in place, ADR-0076 rule 13).

## Clarifications

### Session 2026-12-11 (af-grilling; the maintainer)

Facts found while grounding (develop `828dcfad`): the collector computes the windows `release`, `30`
and `90` (ADR-0097 decisions 1 and 4) and the dashboard document's schema 2 lists exactly these ids;
the application keeps the same list, maps it to the URL values `release`, `30d` and `90d`, and shows
"N per week" under the merges and releases of any window with a length. The window choice is a row of
toggle buttons in the page heading; with five options it no longer fits a 375 px screen. The message
of a window without a start says "Choose 30 or 90 days". FR-37's criterion names the windows
"(since the latest release, 30 or 90 days)" as CR-025 and CR-026 left it.

- Q: Does the dashboard document's schema change? → A: It stays version 2: the window ids `1` and `7`
  are added to the allowed ids, additively. The URL values are `1d` and `7d`; an unknown value falls
  back to the release window. The pull request carries a "Not breaking:" line: the application and
  the collector reach a product together.
- Q: When does a window show a rate per week? → A: Only when the window lasts longer than 7 days, by
  its length, not by its id: the 1-day and 7-day windows and a release window of at most 7 days show
  their counts only.
- Q: How does the window choice fit a 375 px screen? → A: Below 640 px it is a drop-down list (the
  catalogue's select); from 640 px the row of toggle buttons stays.
- Q: What does the release window without a release tag say? → A: "There is no release tag yet, so
  this window has no start. Choose a window in days." (Polish: "… Wybierz okno w dniach."), so the
  text does not list the windows.
- Q: How is FR-37 changed? → A: By change request CR-030 (change, FR-37): "(since the latest release,
  30 or 90 days)" becomes "(since the latest release, 1, 7, 30 or 90 days)"; FR-37 is amended in place
  in this pull request and stays `implemented`; the Impact names ADR-0097's window list (decisions 1
  and 4), schema 2 additive, the glossary's "delivery window" and the technical documentation. No new
  ADR.
- Q: Is CR-030 accepted? → A: Yes, the maintainer accepted it on 2026-12-11, so FR-37 is amended in
  place in this pull request rather than in a later status pull request.

## User Scenarios & Testing *(mandatory)*

### User Story 1 - The last day and the last week of delivery (Priority: P1)

The maintainer opens Delivery and chooses "1 day" or "7 days" to see what merged and how fast since
yesterday or over the last week, with every measure the longer windows have.

**Why this priority**: It is the capability the maintainer asked for.

**Independent Test**: Build the dashboard from facts with merges 2 hours, 3 days and 20 days before
the generation time; choose "1 day": 1 merge; "7 days": 2 merges; "30 days": 3 merges, each window
with its lead time median and sample size.

**Acceptance Scenarios**:

1. **Given** the Delivery page, **When** the window choice is shown, **Then** it offers, in this order,
   "Since the latest release", "1 day", "7 days", "30 days" and "90 days", and "Since the latest
   release" is selected by default.
2. **Given** a document generated at time T, **When** "1 day" or "7 days" is chosen, **Then** the window
   runs from T − 1 day or T − 7 days (exclusive) to T (inclusive) and shows the merges, releases, lead
   time, change failure approximation, time to restore, review measures and agents' cost, every median
   with its sample size.
3. **Given** the "7 days" window is chosen, **When** the page's URL is opened again, **Then** it carries
   `window=7d` and restores "7 days"; `window=1d` restores "1 day".
4. **Given** a URL with an unknown window value, **When** it is opened, **Then** the release window is
   shown.

---

### User Story 2 - Counts, not rates, in short windows (Priority: P1)

In a window of a week or less the maintainer sees how many merges and releases there were, never an
extrapolated rate per week.

**Why this priority**: A rate scaled up from one day misleads ("14 / week" from 2 merges).

**Independent Test**: A 1-day window with 2 merges shows "2" and no line "per week"; the 30-day
window with 6 merges shows "6" and "1.4 per week".

**Acceptance Scenarios**:

1. **Given** the 1-day window with 2 merges, **When** it is shown, **Then** the merges tile reads "2"
   and shows no rate per week.
2. **Given** the 7-day window, **When** it is shown, **Then** merges and releases show counts only.
3. **Given** a latest release 3 days before the generation time, **When** the release window is shown,
   **Then** the merges tile shows its count without a rate per week.
4. **Given** the 30-day or 90-day window, or a release window longer than 7 days, **When** it is shown,
   **Then** merges and releases keep their rate per week.

---

### User Story 3 - The window choice on a phone (Priority: P2)

On a 375 px screen the maintainer picks the window from a drop-down list that fits the screen.

**Why this priority**: Five toggle buttons overflow a phone's width; the page must stay usable.

**Independent Test**: At 375 px the page has no horizontal overflow and the window is chosen from a
drop-down list; at 1280 px the toggle buttons are shown.

**Acceptance Scenarios**:

1. **Given** a screen narrower than 640 px, **When** Delivery is shown, **Then** the window choice is a
   drop-down list with the five windows, labelled like the toggle buttons, and the page does not
   overflow horizontally.
2. **Given** a screen 640 px wide or wider, **When** Delivery is shown, **Then** the window choice is the
   row of toggle buttons.
3. **Given** either form, **When** a window is chosen, **Then** the URL and the measures follow it and
   the table of merged pull requests returns to its first page, as before.

### Edge Cases

- No release tag: the release window has no start and says "Choose a window in days."; the 1-day and
  7-day windows have their measures as the 30-day one does.
- No merge in the last day: the 1-day window shows 0 merges and "no sample" medians with n = 0, never
  a missing window.
- A merge exactly at T − 1 day: outside the 1-day window (the start is exclusive), inside the 7-day one.
- A release window of exactly 7 days: counts only (the rate shows only above 7 days).
- A dashboard document from before this change (three windows only): the application shows the
  windows it finds; choosing a window the document lacks shows nothing rather than failing (the
  application and the collector ship together, so this does not happen in a synced product).
- GitHub unavailable: the new windows give the same reasons as the others.

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: The dashboard document MUST hold the windows `release`, `1`, `7`, `30` and `90`, in this
  order, each computed by the same rules (ADR-0097 decision 4) with start = the generation time minus
  its days; the schema stays version 2 with `1` and `7` added to the allowed window ids.
- **FR-002**: Delivery's window choice MUST offer "Since the latest release", "1 day", "7 days",
  "30 days" and "90 days" in this order (Polish: "Od ostatniego wydania", "1 dzień", "7 dni", "30 dni",
  "90 dni"), with the release window as the default.
- **FR-003**: The URL MUST carry the window as `release`, `1d`, `7d`, `30d` or `90d`, restore it on
  opening, and fall back to `release` for any other value.
- **FR-004**: The rate per week of merges and releases MUST be shown only for a window longer than
  7 days; a shorter or equal window shows its counts only.
- **FR-005**: Below 640 px the window choice MUST be a drop-down list and from 640 px the row of toggle
  buttons; both have the same accessible name and options, and only one is presented at a time.
- **FR-006**: The message of a release window without a start MUST end "Choose a window in days." (Polish:
  "Wybierz okno w dniach.").
- **FR-007**: The change request CR-030 MUST be recorded and FR-37's criterion amended in place to
  "(since the latest release, 1, 7, 30 or 90 days)", FR-37 staying `implemented`; the glossary's
  "delivery window" and the technical documentation MUST name the five windows.
- **FR-008**: The cards, badges and every other page MUST stay unchanged; only Delivery's window choice
  and its rate lines change.

### Key Entities *(include if feature involves data)*

- **Delivery window**: the period (start, generation time] the delivery measures cover; since the latest
  release tag, or the last 1, 7, 30 or 90 days. Its length in seconds decides whether rates per week
  are shown.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: A 1-day window with 2 merges reads "2" with no rate per week.
- **SC-002**: Each of the five windows is restorable from its URL value in one step, and an unknown
  value shows the release window (zero failures in the tests).
- **SC-003**: At 375 px the Delivery page has no horizontal overflow with the window choice shown.
- **SC-004**: Every measure present in the 30-day window is present in the 1-day and 7-day windows,
  every median with its sample size.

## Assumptions

- The windows keep the rules of ADR-0097 decision 4; only the list of day counts grows. ADR-0097's
  text is not edited; CR-030's Impact records that its window list (decisions 1 and 4) is extended.
- The GitHub reads (300 pull requests, runs kept 90 days) already cover the 90-day window, so the
  shorter windows need no new reads.
- The application and the collector reach a product together in one product sync, so an additive enum
  value in schema 2 breaks no consumer (ADR-0074).
- Card and badge styling (T-95, T-99, T-100) and the other pages are out of scope.

## Sources *(mandatory)*

**Jira**: –

| Source | Reference | Used for |
|---|---|---|
| #577 | issue body, 2026-12-11 | scope and acceptance criteria |
| FR-37 | `docs/requirements/requirements.md`, as CR-025 and CR-026 left it | the windows of the delivery metrics |
| ADR-0097 | decisions 1 and 4 | the window rules and the contract's window list |
| ADR-0076 | rule 13 | FR-37 amended in place, stays `implemented` |
| ADR-0074 | breaking-change signals | the additive schema change and its "Not breaking:" line |
| CR-030 | `docs/requirements/changes.md`, accepted 2026-12-11 | FR-37's new window list |
| T-90 | `docs/roadmap.md` (E9) | the roadmap item |
