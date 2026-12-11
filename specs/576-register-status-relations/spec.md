# Feature Specification: One-word register statuses and a Relations column (#576, #574)

**Feature Branch**: `feat/576-register-status-relations`

**Created**: 2026-12-11

**Status**: Draft

**Input**: Task #576 (roadmap item T-89 of epic E7, FR-33) together with Bug #574, one feature and one
pull request. The dashboard's register tables (Requirements, Decisions, Changes) show the status as
one word and the links a row carries in a Relations column; the register rows are read by one shared
splitter that honours an escaped `\|`, so no row is shifted into a wrong column; the three register
rows that break their table today are repaired, and CI `Document IDs` fails a row whose cell count
differs from its header.

## Clarifications

### Session 2026-12-11 (feature grilling; the coordinator as the maintainer's proxy for E7)

Facts found while grounding (develop `ce556379`): exactly three register rows break their table,
FR-43, FR-46 and FR-48, whose acceptance criterion holds `` `Kind: technical – <ci|base merge>: <sentence>` ``:
an unescaped `|` in a code span gives 8 cells under a 7-column header, on GitHub as well (GFM splits
cells before inline parsing). The dashboard contract splits every `|` and takes the first seven
cells, so those rows show their Source as their Status, and their graph node status and cites are
wrong. The CI readers take the status from the last cell, so CI does not see the defect;
`check_changes` reads the Requirements column of a change request from a naive split as well. No
`\|` exists in the registers today. The Requirements table does not show the Source column today.
ADR and change request statuses are already one word; requirement statuses take the forms of
`check_doc_ids.REQ_STATUS` (`proposed`, `accepted`, `implemented`, `verified`, `deprecated`,
`deprecated (→ ID)`). The maintainer said yes on 2026-12-11 to escaping the three cells and to the CI
cell-count rule, inside Bug #574.

- Q: Changes – merge "Affects" and "Issue" into the Relations column? → A: yes; affected requirements
  link to their graph node, the issue to GitHub; Type stays; the Origin column is not parsed.
- Q: Contract version? → A: schema 2, additive: `status` holds the word; a requirement gains
  `replaced_by` (an ID or null); requirement, ADR and change request each gain `relations`, a list of
  `{kind, target}`; `source`, `requirements` and `issue` stay as they are.
- Q: Where does the raw Source text stay reachable? → A: in the contract (`source`) and in the
  Requirements search; it becomes visible in the register details panel of US-53 #578. No tooltip and
  no new column now (nothing shown today is lost).
- Q: Which Source mentions become a requirement's relations? → A: every ID in Source that resolves to
  a requirement row, an ADR file, a change request row or a roadmap item (`replaces X` as "replaces",
  other requirements as "requirement"), every `#N` as an issue, a `withdrawn` marker without a link
  when the Source holds `withdrawn:`, and "replaced by" from the status; an ID that resolves to nothing
  (a spec-local `FR-009`) stays only in the raw Source.
- Q: Where does a relation link? → A: a requirement, change request or roadmap item to its graph node,
  an ADR to its file on GitHub (as the ID column does), an issue to GitHub; without a repository URL a
  relation is plain text, except the graph link, which needs none.
- Q: ADR relations? → A: supersedes, superseded by, refines, and "refined by" derived from the other
  ADRs' `refines` (as the ADR index does).
- Q: A requirement Status cell that is not one of the allowed forms? → A: the contract keeps the raw
  cell as `status`, so the defect stays visible; CI `Document IDs` fails it.
- Q: A row whose cell count differs from its header? → A: the dashboard takes ID, title, MoSCoW and
  phase from the first cells and Source and Status from the last two: the row is shown and never
  shifted.
- Q: The CI cell-count rule? → A: it covers the FR and NFR tables of `docs/requirements/requirements.md`
  and the table of `docs/requirements/changes.md`, through one shared unescaped-pipe splitter, one
  function imported by `check_doc_ids`' readers, `check_changes` and the dashboard; no copies.
- Q: Order of the status filter? → A: lifecycle order: proposed, accepted, implemented, verified,
  deprecated, superseded, rejected; only the words present.

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Every register row shows its own status (Priority: P1)

A maintainer opens Requirements and reads each requirement's status. Today FR-43, FR-46 and FR-48 show
a list of IDs as their status, because a `|` inside their criterion shifts their cells. After this
change every row shows its real status, and the graph's nodes agree.

**Why this priority**: a user-visible defect (Bug #574, P1 by ADR-0056): the page shows wrong data.

**Independent Test**: build the contract from a register whose criterion holds a `|` inside a code
span and an escaped `\|`; the rows keep their status, Source and title in the right fields.

**Acceptance Scenarios**:

1. **Given** a requirement row whose criterion holds an escaped `\|`, **When** the dashboard is built,
   **Then** the row's status, Source and cites come from the right cells, and the title shows `|`
   where the register holds `\|`.
2. **Given** a requirement row with one cell too many (an unescaped `|` in the criterion), **When** the
   dashboard is built, **Then** its ID, title, MoSCoW and phase come from the first cells and its
   Source and status from the last two, never a shifted cell.
3. **Given** the same shapes in a change request row, **When** the dashboard is built, **Then** its
   type, requirements, issue and status come from the right cells.
4. **Given** the register of develop, **When** the dashboard is built, **Then** FR-43 is
   `deprecated` and replaced by FR-46, FR-46 `deprecated` and replaced by FR-48, FR-48
   `implemented`, and each keeps its whole Source.

---

### User Story 2 - The register is well formed and CI keeps it so (Priority: P1)

A reader of `docs/requirements/requirements.md` on GitHub sees FR-43, FR-46 and FR-48 under the right
columns, and a new row with an unescaped `|` cannot reach `develop`.

**Why this priority**: the same defect at its source; GitHub renders the three rows wrongly too.

**Independent Test**: run `Document IDs` on a register with a row whose cell count differs from its
header: it fails with the file, the line, the ID and both counts; the repository passes.

**Acceptance Scenarios**:

1. **Given** the three rows, **When** their `|` inside the code span is written `\|`, **Then** each row
   has as many cells as its header and the wording is unchanged.
2. **Given** a requirement row or a change request row with more or fewer cells than its table's
   header, **When** `Document IDs` runs, **Then** it fails naming `file:line`, the ID and both counts.
3. **Given** a row with an escaped `\|`, **When** `Document IDs` runs, **Then** the escaped pipe is not
   counted as a cell boundary and the row passes.
4. **Given** a change request whose Change cell holds an escaped `\|`, **When** `Document IDs` checks
   its Requirements column, **Then** it reads the right cell.

---

### User Story 3 - A one-word status and the relations beside it (Priority: P1)

A maintainer scans the Requirements, Decisions and Changes tables. Each Status cell holds one word;
what replaces what, which change request, issue and ADRs a row names, and which ADRs supersede or
refine each other appear in a Relations column whose entries are links. The status filter offers only
the words present, in lifecycle order.

**Why this priority**: the maintainer's feedback of 2026-12-11, the content of T-89.

**Independent Test**: open each register page on the test document; the Status cells hold single
words, `FR-91` shows `deprecated` with "replaced by FR-90" under Relations, the filter's options are
the words present, and each relation's link points where FR-005 says.

**Acceptance Scenarios**:

1. **Given** a requirement with status `deprecated (→ FR-25)`, **When** Requirements is shown, **Then**
   its Status is `deprecated` and its Relations start with "replaced by FR-25", a link to FR-25's
   graph node.
2. **Given** a requirement whose Source is `CR-014; replaces FR-46; issue #373; ADR-0041, ADR-0056`,
   **When** Requirements is shown, **Then** its Relations hold "replaces FR-46", CR-014, #373, ADR-0041
   and ADR-0056, each a link.
3. **Given** a plain `deprecated` requirement whose Source holds `; withdrawn: <reason>`, **When**
   Requirements is shown, **Then** its Relations hold a "withdrawn" marker without a link.
4. **Given** an ADR with `supersedes`, `superseded-by` or `refines`, or one that another ADR refines,
   **When** Decisions is shown, **Then** its Relations hold supersedes / superseded by / refines /
   refined by with links to the ADR files.
5. **Given** a change request, **When** Changes is shown, **Then** one Relations column holds the
   requirements it affects (links to graph nodes) and its issue (a link to GitHub); there are no
   separate "Affects" and "Issue" columns.
6. **Given** a register whose rows hold `proposed`, `accepted` and `deprecated`, **When** the status
   filter is opened, **Then** it offers exactly those three words, in lifecycle order.
7. **Given** a search for text only the Source of a requirement holds, **When** the user types it into
   the Requirements search, **Then** that requirement is found.
8. **Given** the graph, **When** a requirement node is selected, **Then** its status is the same word
   the table shows; a `deprecated` node still counts as retired.

---

### Edge Cases

- A Status cell that is none of the allowed forms: the contract keeps the raw cell; CI fails it.
- A row with fewer cells than its header: the first and the last cells are taken as far as they reach;
  no cell is invented, and a missing field is empty.
- A Source ID that resolves to nothing (`spec 429 FR-009`, `vault hub`, `constitution VIII`): no
  relation; the text stays in `source`.
- An ID named twice in a Source, or named both as `replaces X` and elsewhere: one relation, the more
  specific kind ("replaces") wins.
- A requirement that names itself in its Source: no self-relation.
- A requirement that another row's status deprecates in its favour (`FR-01` is `deprecated (→ FR-11)`)
  but whose own Source does not say `replaces FR-01`: no "replaces" relation is derived (Q4 takes the
  row's own Source and status); the graph keeps that edge through the cites.
- No repository URL (no `origin` on GitHub): ADR and issue relations are plain text; graph links work.
- A Source `#N` that is a pull request rather than an issue: it is still shown as `#N` linking to the
  GitHub issue URL, which GitHub redirects to the pull request.
- An ADR without frontmatter relations and refined by no other: an empty Relations cell (a dash).
- A change request's Requirements cell `FR-58 → FR-63`: both requirements are relations.

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: One function in `scripts/ci/check_doc_ids.py` MUST split a register row into cells on
  `|` not preceded by `\`; the requirement and change request readers of CI `Document IDs` and the
  dashboard contract MUST use it, and no reader keeps its own copy.
- **FR-002**: The dashboard contract MUST read a requirement row's ID, title, MoSCoW and phase from
  its first cells and its Source and Status from its last two, and a change request row's ID from its
  first cell and its Type, Requirements, Origin, Impact, Issue and Status from its last six (the Change,
  its free text, is what lies between), so a row with a wrong cell count is never shifted; `\|` in a
  cell MUST read as `|`.
- **FR-003**: CI `Document IDs` MUST fail every row of the FR and NFR tables of
  `docs/requirements/requirements.md` and of the table of `docs/requirements/changes.md` whose cell
  count differs from its table's header, naming `file:line`, the ID and both counts.
- **FR-004**: The cells of FR-43, FR-46 and FR-48 MUST write the `|` inside their code span as `\|`;
  no other register line changes.
- **FR-005**: The contract MUST give each requirement `status` as the word of its allowed form
  (`deprecated (→ X)` gives `deprecated`) or, when the cell is no allowed form, the raw cell;
  `replaced_by` as the target of `deprecated (→ X)` or null; and `relations`: "replaced-by" first,
  then from Source "replaces" (`replaces X`), "change" (CR), "adr", "requirement", "item" (roadmap
  item) for IDs that resolve, "issue" for `#N`, and "withdrawn" when the Source holds `withdrawn:`.
- **FR-006**: The contract MUST give each ADR `relations` "supersedes", "superseded-by" and "refines"
  from its frontmatter and "refined-by" from the ADRs whose `refines` name it, and each change request
  `relations` "requirement" for each requirement its Requirements column names and "issue" for its
  issue.
- **FR-007**: The graph node of a requirement MUST carry the same status word as the table.
- **FR-008**: Requirements, Decisions and Changes MUST show the status as the word and a Relations
  column whose entries link; an entry of a directional kind carries its label (replaced by, replaces,
  supersedes, superseded by, refines, refined by; withdrawn has no target), an ID or `#N` of the
  other kinds speaks for itself. Links: a requirement, change request or roadmap item
  to its graph node, an ADR to its file on GitHub, an issue to GitHub; without a repository URL, ADR
  and issue entries are plain text. Changes MUST NOT show separate "Affects" and "Issue" columns.
- **FR-009**: Each register's status filter MUST offer only the words present, in the order proposed,
  accepted, implemented, verified, deprecated, superseded, rejected (any other word after them,
  alphabetically).
- **FR-010**: The Requirements search MUST match the raw Source text too.
- **FR-011**: The contract schema MUST stay version 2 and change additively; `source`, `requirements`
  and `issue` keep their meaning.
- **FR-012**: Tests MUST cover a `|` inside a code span, an escaped `\|`, every status form found on
  develop (`implemented`, `accepted`, `proposed`, `deprecated (→ FR-NN)`, `deprecated (→ NFR-NN)`) and
  the allowed `verified` and plain `deprecated` with `; withdrawn:`, the ADR statuses `accepted`,
  `proposed`, `superseded` and the change request statuses `accepted`, `proposed`, `rejected`.

### Key Entities

- **Register row**: one line of a register table; its cells split on unescaped `|`; its header gives
  the expected count.
- **Relation**: a typed link a row carries: kind (replaced-by, replaces, change, adr, requirement,
  item, issue, withdrawn, supersedes, superseded-by, refines, refined-by) and target (an ID, `#N`, or
  none for withdrawn).
- **Status word**: the lifecycle word of a requirement, ADR or change request.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: On develop's registers, 0 Status cells on the three pages hold more than one word, and
  FR-43, FR-46 and FR-48 show `deprecated`, `deprecated`, `implemented`.
- **SC-002**: 0 rows of `requirements.md` and `changes.md` have a cell count different from their
  header, and CI fails the first one that would.
- **SC-003**: Each register's status filter offers only words present in its rows (at most 7 options).
- **SC-004**: Every relation shown for develop's registers points to an existing row, ADR file,
  roadmap item or issue.
- **SC-005**: No register row changes apart from the three escaped cells; the register's rules section
  names the new CI rule (review R1-6, constitution II).

## Assumptions

- The app and the contract script ship together (local mode and the CI snapshot), so an additive
  change within schema 2 has no older reader.
- The register tables keep their column order (the readers rely on first and last cells only for the
  fields named in FR-002).
- The graph's edges stay as they are; its `cites` still come from the raw text.
- The details panel for the full Source, criterion and ADR body is US-53 #578.

## Sources *(mandatory)*

**Jira**: –

| Source | Reference | Used for |
|---|---|---|
| #576 | T-89, 2026-12-11 | one-word statuses, the Relations column, the filter |
| #574 | Bug, 2026-12-11 | the shared splitter, the three cells, the CI cell-count rule |
| T-89 | E7 #379, issue #576 | the roadmap item |
| FR-33 | accepted | "the registers with their statuses" |
| FR-34 | accepted | the graph node status |
| ADR-0062 | accepted | the `dashboard.json` contract, schema 2 |
| ADR-0097 | accepted | the contract computes, the app renders |
| ADR-0007 | accepted | CI `Document IDs` |
| ADR-0056 | accepted | a user-visible defect is at least P1 |
