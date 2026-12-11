# Feature Specification: Every change since the latest release on Overview (#575)

**Feature Branch**: `fix/575-release-list`

**Created**: 2026-12-11

**Status**: Draft

**Input**: Bug #575 (epic E7 #379): Overview's Release section lists only the 10 newest changes.
It says "59 changes since" but shows 10 in a bare list, with no way to see the rest, against
UX-TABLE-01 (records in the data table) and UX-TABLE-02 (paged, row count shown). The dashboard
document also cuts the list of changes at 100 with or without a release tag, so above 100 changes
the count is wrong. Every change since the latest release must be reachable, and the count must be
the real one.

## Clarifications

### Session 2026-12-11 (feature grilling; the coordinator as the maintainer's proxy for E7)

Facts found while grounding (develop `ce556379`): the Overview page cuts the list at 10 changes
(`SINCE_SHOWN`) and shows them in a bare list; the dashboard contract cuts `release.since` at 100
changes (`SINCE_LIMIT`) whether or not a release tag exists, so its length is never above 100.
`release.since` has one reader, Overview; Delivery's release window reads the tag itself. Spec 200
documents the cap of 100 only for a repository without a tag. The data table's client mode takes up
to 1,000 rows, and UX-TABLE-05 sends a list of more than 1,000 records to server mode. `develop` is
62 changes past `v0.3.5` today.

- Q: Cap? → A: With a tag, the document lists up to 1,000 changes since it (the client-mode limit,
  UX-TABLE-05); with no tag, the newest 100 as today; the document always gives the true count.
- Q: Contract field? → A: `release.since_total`, an integer ≥ 0, required in the schema because the
  generator always writes it; additive in schema 2, no `schema` bump; the application reads it
  directly, with no fallback.
- Q: Place? → A: The data table in place in Overview's Release section, no new page; its state
  (search, page, page size, sort, type filter) lives in the URL of the Overview page.
- Q: Columns? → A: In this order: subject (the naming column, strong text, UX-TABLE-01), type
  (a badge, with a filter), pull request (`#n` in the monospace face, linking to the pull request on
  GitHub; "–" without one), date (sortable). The default order is the document's (newest merge
  first). The search covers the subject, which holds the issue number.
- Q: Type filter options? → A: The Conventional Commits types present in the list, plus "No type"
  for a change whose subject has none (a direct commit).
- Q: Count line? → A: Above the table: "59 changes since" when every change is listed; when the
  list is cut, "Newest 1,000 of 1,234 changes since" (with a tag) or "Newest 100 of 140 changes"
  (no tag; the line above already says "No release yet."); Polish wording too.
- Q: Tests and baselines? → A: Application tests (59 changes → 25 rows, "59", page 2 from the URL;
  the type filter and the search), a contract test above the cap (the cap made small: the list cut,
  the total true; no tag: the newest N of the total), one new end-to-end state "overview release
  paged" (59 changes, page 2, accessibility check and screenshot), and new Overview baselines from CI.
- Q: Docs? → A: `docs/tech.md` (the contract paragraph) names the total and both caps; specs 200 and
  235 stay as merged records, cited here.

## User Scenarios & Testing *(mandatory)*

### User Story 1 - See every change since the latest release (Priority: P1)

The maintainer opens Overview before a release and wants to see what the release will contain.
Every change since the latest release tag is in a paged table in the Release section, which they
can page through, search and filter by type, and each change links to its pull request.

**Why this priority**: This is the defect: today 49 of 59 changes cannot be seen at all.

**Independent Test**: Serve a document with 59 changes since the tag and open Overview: the table
shows 25 rows, the total 59 and a second and third page; page 2 opens from the URL.

**Acceptance Scenarios**:

1. **Given** 59 changes since `v0.3.5`, **When** Overview opens, **Then** the line says "59 changes
   since", the table shows the 25 newest with the row count 59 and the page of all pages.
2. **Given** that table, **When** the URL asks for page 2, **Then** rows 26–50 show, and reloading
   the URL keeps the page.
3. **Given** that table, **When** the maintainer filters by the type `fix` or searches for an issue
   number, **Then** only the matching changes show, and the filter and the search are in the URL.
4. **Given** a change without a pull request (a direct commit), **When** it shows, **Then** its pull
   request cell says "–" and its type is "No type", which the type filter offers.
5. **Given** no change since the tag, **When** Overview opens, **Then** it says "No change since the
   release." and shows no table.

---

### User Story 2 - The count is the real one (Priority: P1)

Above the document's cap, the maintainer still sees the true number of changes, and the page says
in words that the list is cut.

**Why this priority**: The count line is wrong today as soon as a release has more than 100 changes,
and `develop` is at 62.

**Independent Test**: Build the document of a repository with more changes than the cap (the cap
made small in the test): the list holds the cap, the total holds the true count.

**Acceptance Scenarios**:

1. **Given** a release tag and more changes since it than the cap, **When** the document is built,
   **Then** it lists the newest changes up to the cap and gives the true total.
2. **Given** no release tag and more than 100 changes, **When** the document is built, **Then** it
   lists the newest 100 and gives the true total; Overview says "Newest 100 of N changes".
3. **Given** a cut list with a tag, **When** Overview opens, **Then** it says "Newest 1,000 of N
   changes since".
4. **Given** at most the cap of changes, **When** the document is built, **Then** the total equals
   the length of the list.

---

### Edge Cases

- No release tag: the line says "No release yet."; below it the newest 100 changes and the true
  count.
- No commit on the integration branch (empty history): no tag, no change, total 0.
- A change whose subject is not a Conventional Commit: type "No type", pull request "–" when the
  subject names none.
- A URL with a page past the last one, an unknown type in the filter or a page size not offered:
  the table falls back as every other table does (the catalogue's URL state).
- Polish: the count line, the cut line and "No type" read in Polish.

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: The dashboard document MUST give `release.since_total`, the number of changes of the
  integration branch that the latest release tag does not contain (with no tag: every change),
  whatever the cap.
- **FR-002**: The document MUST list in `release.since` every such change, newest first, up to
  1,000 with a tag and 100 without one.
- **FR-003**: The schema MUST describe `release.since_total` as a required integer ≥ 0; the schema
  number stays 2.
- **FR-004**: Overview's Release section MUST show the listed changes in the data table, paged with
  25 rows by default, showing the row count and the page of all pages; its search, filter, sort and
  page MUST live in the Overview URL.
- **FR-005**: The table MUST have the columns subject (first, strong), type (badge, filterable),
  pull request (`#n` linking to the pull request on GitHub, "–" without one) and date (sortable), in
  the document's order by default; the search MUST cover the subject.
- **FR-006**: The type filter MUST offer the types present in the list, plus "No type" when a change
  has none.
- **FR-007**: The line above the table MUST give the true total: "N changes since" when every change
  is listed, "Newest M of N changes since" when the list is cut with a tag, and "Newest M of N
  changes" when it is cut without one; in English and Polish.
- **FR-008**: `docs/tech.md` MUST name `release.since_total` and both caps.

### Key Entities

- **Release**: the latest release tag (name, date, commit) or none, the changes since it (each with
  subject, type, issue, pull request, commit and date), and their true total.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: With 59 changes since the latest release, all 59 can be reached on Overview (3 pages of
  at most 25), and the page shows 59.
- **SC-002**: With more changes than the cap, the shown total equals the true number of changes,
  and the page says the list is cut.
- **SC-003**: A filtered, searched or paged view of the release table can be shared by its URL and
  opens the same view.
- **SC-004**: The Overview pages pass the accessibility check with no violation, the new paged state
  included.

## Assumptions

- The cap of 1,000 with a tag is never reached in practice; it keeps the table in the client mode
  that UX-TABLE-05 allows.
- The dashboard application and the contract script ship together (the dashboard bundle of US-17),
  so a required field needs no fallback for an older document.
- The other dashboard work in flight (Delivery and the execution card, the registers, the shell)
  touches other parts; shared files (the schema, the test document, the texts) get only additive,
  local edits.

## Sources *(mandatory)*

**Jira**: –

| Source | Reference | Used for |
|---|---|---|
| #575 | issue, 2026-12-11 | the defect, the expected result and the acceptance criteria |
| FR-33 | requirements register, accepted | the dashboard on one versioned `dashboard.json` |
| ADR-0062 | accepted | the contract and Overview as the landing view |
| specs/200-dashboard-contract | spec.md edge cases, plan.md | the cap of 100 and `release` as merged |
| specs/235-dashboard-app | spec.md | Overview's Release section as merged |
| design/UX.md | UX-TABLE-01, UX-TABLE-02, UX-TABLE-05 | the data table, paging and the client-mode limit |
| E7 | docs/roadmap.md, epic #379 | the epic the fix belongs to (v0.4.0) |
