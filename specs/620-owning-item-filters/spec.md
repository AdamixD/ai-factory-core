# Feature Specification: Owning item and epic on every issue and pull request in the dashboard, with filters (#620)

**Feature Branch**: `feat/620-owning-item-filters`

**Created**: 2026-12-11

**Status**: Draft

**Input**: Task T-95 #620 (E9): every place of the dashboard that shows a pull request (Work in progress,
Delivery, the execution card) shows the User Story, Task or Bug it belongs to and its epic, Plan's card says
how many open pull requests the item has, and Work and Delivery can be filtered by epic and by item (for
example all pull requests of US-18). Today a pull request gets an item only when its branch's issue is a
roadmap row's issue: a Bug shows as `#619`, no row shows an epic, and Work filters only by checks. The
maintainer's dashboard feedback of 2026-12-11.

## Clarifications

### Session 2026-12-11 (af-grilling; the maintainer answered himself)

- Q: Where does the owner of an issue live in the contract? → A: A new top-level list `issues` in
  `dashboard.json`, additive in schema 2 without a version bump: every issue the snapshot knows, with its
  number, title, type, GitHub parent and the computed item and epic. Open and merged pull requests reference
  it through their existing `issue`. The contract computes, the app renders (FR-33, ADR-0097); products get
  the script and the bundle in one sync.
- Q: Which item and epic own a pull request? → A: Its item is the roadmap row whose issue is the branch's
  issue; else the roadmap row of that issue's GitHub parent (a Bug that is a sub-issue of US-18 belongs to
  US-18); else the issue itself (`#619`, with its type). Its epic is the first ancestor of type Epic (or an
  epic row), shown as its roadmap ID (`E8`) or as `#N` when the epic has no row.
- Q: Where do the links of the column "Item · epic" lead? → A: The item and the epic link to their GitHub
  issues, like every other issue link of the dashboard; filtering is done with the toolbar's filters.
- Q: What does Plan's card show? → A: "Open pull requests: n", only when n > 0, linking to Work filtered by
  the item (`?item=<ID>`); merged pull requests stay as today (the `#N` links and "Execution card"). Work
  lists open pull requests only, so the number matches the view the link opens.
- Q: How do the filters behave? → A: Multi-select faceted filters "Epic" and "Item" in the URL on Work and on
  Delivery's table of merged pull requests. Their options are the values of the table's rows, with counts,
  plus the URL's value when it is a known item or epic, so `?item=US-18` without open pull requests shows the
  empty state with US-18 chosen, not every pull request. The URL also accepts a single value
  (`?item=US-18`). A pull request whose branch names no issue ("–") has no option and is excluded by any
  active filter. An unknown value falls back to the default (UX-FILTER-01).
- Q: One column "Item · epic" or two? → A: Two adjacent columns "Item" and "Epic" on Work and Delivery, each
  with its links, sortable and with its own filter (the catalogue's faceted filter filters its own column,
  UX-FILTER-02, so the catalogue block stays unchanged); on the execution card two badges next to the pull
  request's number.

## User Scenarios & Testing *(mandatory)*

### User Story 1 - See what each pull request belongs to (Priority: P1)

The maintainer opens Work in progress and sees, for every open pull request, the item it belongs to (US-18,
T-95 or the Bug `#619`) and that item's epic (E8, E9), each a link to its GitHub issue. The execution card and
Delivery's table of merged pull requests show the same.

**Why this priority**: This is the feedback: without the owner and the epic the maintainer cannot tell which
work a pull request advances, and a Bug without a roadmap row shows only a number.

**Independent Test**: Build the document from a GitHub where an open pull request's branch names a Bug with no
roadmap row whose parent is the epic E8's issue: Work shows `#<bug>` as its item and `E8` as its epic.

**Acceptance Scenarios**:

1. **Given** an open pull request whose branch names a roadmap row's issue (US-18), **When** Work opens,
   **Then** its row shows the item US-18 and the epic of US-18's issue, both linking to their GitHub issues.
2. **Given** an open pull request whose branch names a Bug that has no roadmap row and whose GitHub parent is
   E8's issue, **When** Work opens, **Then** its row shows the item `#<bug>` (type Bug) and the epic E8.
3. **Given** a Bug that is a sub-issue of US-18, **When** its pull request is shown, **Then** its item is
   US-18 and its epic is US-18's epic.
4. **Given** an epic issue that has no roadmap row, **When** a pull request under it is shown, **Then** its
   epic shows as `#<epic issue>`.
5. **Given** a pull request whose branch names no issue, **When** it is shown, **Then** its item and epic
   show "–" in Work's and Delivery's tables, and its execution card has no item or epic badge.
6. **Given** a merged pull request in Delivery's window or on its execution card, **When** it is shown,
   **Then** it carries the same item and epic as it would on Work.

---

### User Story 2 - Filter pull requests by epic and by item (Priority: P1)

The maintainer filters Work, or Delivery's merged pull requests, by one or more epics or items, and shares the
link: the view opens the same after a reload or on another machine.

**Why this priority**: The feedback asks for "all pull requests of US-18" and for a view of one epic; without
the filter the column alone does not answer it on a long table.

**Independent Test**: Open Work with `?item=US-18`: only US-18's pull requests are listed, the filter shows
US-18, and a reload keeps it.

**Acceptance Scenarios**:

1. **Given** open pull requests of E8's stories, tasks and Bugs (one Bug with no roadmap row) and of other
   epics, **When** Work is filtered by E8, **Then** exactly E8's pull requests are listed, the rowless Bug
   included.
2. **Given** Work opened with `?item=US-18`, **When** the page loads and again after a reload, **Then** only
   US-18's pull requests are listed and the Item filter shows US-18.
3. **Given** a pull request whose branch names no issue, **When** any Epic or Item filter is active, **Then**
   it is not listed.
4. **Given** `?item=US-18` and no open pull request of US-18, **When** Work opens, **Then** the table shows its
   empty state with US-18 chosen, not every pull request.
5. **Given** an Item or Epic value in the URL that the dashboard does not know, **When** the page opens,
   **Then** the filter falls back to none, without an error.
6. **Given** Delivery's window and an Epic filter, **When** both are set, **Then** the table lists the merged
   pull requests of that window and that epic, and the window's measures are unchanged.

---

### User Story 3 - Jump from Plan to an item's open pull requests (Priority: P2)

On Plan, an item's card says how many open pull requests the item has and links to Work filtered by the item.

**Why this priority**: It connects the plan to the work in progress; useful, but the column and the filters
carry the main value.

**Independent Test**: An item with two open pull requests (one of them a Bug's under the item) shows "Open
pull requests: 2"; the link opens Work with `?item=<ID>` listing those two.

**Acceptance Scenarios**:

1. **Given** an item with open pull requests, **When** Plan shows its card, **Then** it reads "Open pull
   requests: n" and links to Work filtered by the item.
2. **Given** an item without open pull requests, **When** Plan shows its card, **Then** no such line shows,
   and its merged pull requests keep their `#N` links and "Execution card".

---

### User Story 4 - Live pull requests keep their owner (Priority: P2)

On the published dashboard the open pull requests are read live (US-41). A live pull request whose issue the
snapshot knows shows its item and epic; one whose issue the snapshot does not know shows "–, next snapshot".

**Why this priority**: Without it the live layer would show fewer owners than the snapshot, or a wrong one.

**Independent Test**: Overlay the snapshot with a live list holding a pull request of a known Bug and one of an
issue opened after the snapshot: the first shows its item and epic, the second "–, next snapshot".

**Acceptance Scenarios**:

1. **Given** a live pull request whose branch names an issue the snapshot knows, **When** Work shows it,
   **Then** its item and epic are those of the snapshot's map.
2. **Given** a live pull request whose branch names an issue the snapshot does not know, **When** Work shows
   it, **Then** its item and epic read "–, next snapshot" and any active Epic or Item filter excludes it.

### Edge Cases

- GitHub unavailable (offline, `gh` missing): roadmap rows still give the item of a pull request whose issue
  is a row's issue; types, parents and epics are unknown, so the epic shows "–".
- A `gh` without issue types or parents: the item still comes from the roadmap; the type and the parent are
  unknown, and the epic shows "–".
- A parent chain that loops or is longer than the issues read: the walk stops at an issue already seen or
  unknown, and the epic is "–" when no Epic was reached.
- An issue past the read limit of all issues: it is unknown to the map, so its pull request shows the roadmap
  item if any and the epic "–".
- An Epic issue whose branch has a pull request (planning work on the epic itself): its item is the epic's
  row or `#N`, and its epic is itself.
- An item ID shared by several pull requests: the filter counts and lists all of them.
- Two filters at once: a row must match both (Epic and Item), as every faceted filter does today.

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: The dashboard document MUST hold a list of the issues it knows: every open issue, every issue a
  roadmap row, an open pull request or a merged pull request names, and every ancestor of those through the
  GitHub parent; each with its number, title, type (Epic, User Story, Task, Bug or unknown), GitHub parent
  number, and its computed item and epic.
- **FR-002**: An issue's item MUST be the roadmap row whose issue it is (an epic row's issue is its own item); else the roadmap row
  (not an epic) of its GitHub parent; else the issue itself.
- **FR-003**: An issue's epic MUST be the first issue on its parent chain, itself included, that is of type
  Epic or is an epic row's issue, named by its roadmap ID when it has a row and by `#N` otherwise; with no such
  issue the epic is unknown.
- **FR-004**: An item or epic MUST carry what the app needs to label and link it: the roadmap ID when it has a
  row, the issue number when it has one, and the issue's type.
- **FR-005**: The change to the document MUST be additive within schema 2: no existing field changes meaning,
  and the schema describes the new list.
- **FR-006**: Work and Delivery's table of merged pull requests MUST show each pull request's item and epic in
  two adjacent columns "Item" and "Epic", each linking to its GitHub issue when the issue and the repository's
  address are known, and "–" when unknown; the execution card MUST show them as badges next to its number with
  the same links, and leave out a badge it does not know (a badge "–" says nothing a missing badge does not).
- **FR-007**: Work and Delivery's table of merged pull requests MUST offer multi-select filters "Epic" and
  "Item" kept in the URL; options are the values of the table's rows with their counts plus a known value from
  the URL; a single value in the URL is accepted; an unknown value falls back to none (UX-FILTER-01); a row
  without an item or epic is excluded while that filter is active.
- **FR-008**: Plan's item card MUST show "Open pull requests: n" when the item owns at least one open pull
  request, linking to Work filtered by the item.
- **FR-009**: The live layer MUST take a live pull request's item and epic from the snapshot's issue list, and
  show "–, next snapshot" when the issue is not in it.
- **FR-010**: Every new label MUST exist in English and Polish and use the existing visual tokens of the
  dashboard (outline badge, link look), so a later colour change restyles them.
- **FR-011**: The search box of Work and of Delivery's table MUST also match the item and epic labels.

### Key Entities

- **Issue**: a GitHub issue the snapshot knows; number, title, type, parent, item and epic.
- **Owner**: the item (a roadmap row or the issue itself) and the epic of an issue; what a pull request shows
  and is filtered by.
- **Pull request**: an open or merged pull request; points at its issue through its branch name, and so at its
  owner.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: On a snapshot of core, every open pull request whose branch names an issue shows an item, and
  every one whose issue has an Epic ancestor shows that epic (100% of the fixture's cases).
- **SC-002**: Filtering Work by an epic lists exactly that epic's pull requests in the fixture, rowless Bugs
  included, with no other row.
- **SC-003**: A filtered view opened from a copied link shows the same rows as the original (reload test).
- **SC-004**: The document of core grows by less than 150 KB, and building it needs no more GitHub requests
  than before (the issue list is read in the existing call).
- **SC-005**: Work, Delivery and the execution card pass the accessibility checks with no new violation, in
  English and Polish, light and dark.

## Assumptions

- The roadmap is the only place where an item has an ID; GitHub's sub-issue parent is the only link from an
  issue to its epic (ADR-0040, ADR-0043). An item without an issue has no pull request, so it needs no epic
  here.
- The existing read of every issue (`state all`, up to 1,000) may carry the parent and title, so no new request
  is needed.
- Overview's lists of open Bugs and deferred findings, the Jira key (T-96) and Plan's live state (US-55) are out
  of scope.
- The visual review running in parallel may restyle labels later; this work uses the existing tokens.

## Sources *(mandatory)*

**Jira**: –

| Source | Reference | Used for |
|---|---|---|
| #620 | issue body, 2026-12-11 | scope and acceptance criteria |
| FR-33 | requirements register, accepted | the dashboard shows items and open pull requests |
| FR-37 | requirements register, implemented | the execution card and Delivery's merged pull requests |
| FR-54 | requirements register, implemented | the live layer of open pull requests |
| ADR-0040 | accepted | work item types and epics |
| ADR-0043 | accepted | issue types and parents on GitHub |
| ADR-0062 | accepted | the `dashboard.json` contract and its app |
| ADR-0084 | accepted | the live layer and "–, next snapshot" |
| ADR-0097 | accepted | the contract computes, the app renders |
| T-95 | `docs/roadmap.md`, Later | the roadmap row this work closes |
