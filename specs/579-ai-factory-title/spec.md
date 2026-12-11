# Feature Specification: "AI Factory" in the sidebar header, the repository in a line under each page header (#579)

**Feature Branch**: `feat/579-ai-factory-title`

**Created**: 2026-12-11

**Status**: Draft

**Input**: Task #579 (T-91, epic E7 #379): the dashboard's sidebar header shows the repository
`owner/repo`, which can be long and is cut there. The maintainer decided on 2026-12-11 that the
sidebar header shows "AI Factory" with the mode underneath, and the repository name moves to a line
under each page header, where it has the page's full width:
`AdamixD/ai-factory-core · develop @ 8da21de · <generated at>`, the name linked to the repository on
GitHub, long names wrapped, never truncated. The browser tab reads `AI Factory · <repository>`, and
Overview keeps the name in its description. Presentation only (FR-33, ADR-0062).

## Clarifications

### Session 2026-12-11 (feature grilling; the coordinator as the maintainer's proxy for E7)

Facts found while grounding (develop `53e32eaf`, then `1cf1fa8f`): the sidebar header shows the
document's repository name with "CI snapshot" / "Local mode" ("Migawka z CI" / "Tryb lokalny")
under it; the document title is `<page> · Dashboard · owner/repo`. No single line under the page
header exists today: the header bar shows "Generated <date time>" (snapshot) or "Updated <time>"
(local), hidden on screens narrower than 640 px, and each panel shows its own source label
("snapshot of `develop` @ `8da21de`, 10:00", or "live, 10:02" for a panel fed by the live GitHub
read, US-41) – five of them on Overview. The dashboard document already carries the repository's
name and address and the snapshot's branch, commit, time and mode, so no contract change is needed.
The sidebar and the page header are catalogue blocks shared with products; the change stays in the
dashboard application. The end-to-end run uses one 1280×1080 viewport and every one of its
baselines shows the sidebar header.

- Q: Placement? → A: One new shared line under every page header (a dashboard component; no
  catalogue change to the shell or the page header); the per-panel source labels stay unchanged.
- Q: Content? → A: `<owner/repo> · <branch> @ <sha> · Generated <date time>` for a CI snapshot and
  `<owner/repo> · <branch> @ <sha> · Updated <time>` in the local mode (the time of the last
  refresh); branch and commit as code, like the panel labels; a segment whose value is missing
  (name, branch or commit) is left out.
- Q: The header bar's "Generated …" / "Updated …"? → A: Moved into the line and removed from the
  header bar, which keeps the language and colour mode switches.
- Q: Link? → A: The repository name links to the repository's address like the other GitHub links
  (a new tab, the external-link icon); plain text without an address; the commit stays plain text.
- Q: Long names? → A: The line wraps and the name breaks anywhere when it must, never truncates; an
  end-to-end check at 375×812 with a 60-character name asserts no horizontal overflow; a unit test
  covers the content.
- Q: Sidebar texts? → A: The name is "AI Factory" in both languages (a product name, not
  translated); the second line keeps today's "CI snapshot" / "Local mode" ("Migawka z CI" /
  "Tryb lokalny"), which is what the maintainer saw; no second line before the document loads.
- Q: Browser tab? → A: `<page> · AI Factory · <repository name without owner>`; without a name
  `<page> · AI Factory`.
- Q: Loading and failure? → A: A one-line placeholder while the document loads (no layout shift
  when it arrives); no line when loading fails (the error state explains).
- Q: Which pages? → A: Every routed page: Overview, Plan, Work in progress, Delivery, the execution
  card, Graph, the four registers and My branch (local); not the not-found and route-error states.
  Overview keeps the repository name in its description.
- Q: Records? → A: No requirement change (FR-33 covers it), no ADR; one sentence in `docs/tech.md`'s
  dashboard paragraph; roadmap row T-91 (E7, FR-33, `done`) through `af-roadmap`.

## User Scenarios & Testing *(mandatory)*

### User Story 1 - The sidebar names the tool, not the repository (Priority: P1)

A maintainer opens the dashboard of a repository with a long name. The sidebar header reads
"AI Factory" with the mode under it ("CI snapshot" or "Local mode"), whatever the repository is
called, so the header is never cut and looks the same in core and in every product.

**Why this priority**: the maintainer's decision; the cut name in the sidebar is the defect seen.

**Independent Test**: open any page with a document whose repository name is 60 characters long;
the sidebar header shows "AI Factory" and the mode, expanded and collapsed, and no repository name.

**Acceptance Scenarios**:

1. **Given** a CI snapshot of `AdamixD/ai-factory-core`, **When** any page opens, **Then** the
   sidebar header reads "AI Factory" over "CI snapshot" (Polish: "AI Factory" over "Migawka z CI").
2. **Given** the local mode, **When** any page opens, **Then** the second line reads "Local mode"
   ("Tryb lokalny").
3. **Given** the sidebar collapsed to icons, **When** the maintainer looks at its header, **Then**
   no repository name appears there.
4. **Given** the document has not loaded yet, **When** the page shows, **Then** the header reads
   "AI Factory" with no second line.

---

### User Story 2 - Every page names its repository and commit (Priority: P1)

Under each page's title and description, one line says which repository, branch and commit the
page shows and how fresh it is: `AdamixD/ai-factory-core · develop @ 8da21de · Generated 11 Dec
2026, 09:00`. The repository name opens the repository on GitHub in a new tab. On a phone the line
wraps; the name is never cut.

**Why this priority**: the repository name must stay visible after leaving the sidebar, and the
freshness text is hidden on phones today.

**Independent Test**: open each routed page with the test document; the line under the header shows
the name linked to the repository's address, the branch and commit as code, and the generated time;
at 375 px with a 60-character name the page has no horizontal scroll.

**Acceptance Scenarios**:

1. **Given** a CI snapshot, **When** any routed page opens, **Then** the line under its header reads
   `<owner/repo> · <branch> @ <commit> · Generated <date time>`, and the name links to the
   repository in a new tab.
2. **Given** the local mode, **When** any routed page opens, **Then** the line ends with
   `Updated <time>`, the time of the last refresh, and changes with each refresh that brings a new
   document.
3. **Given** a document without a repository address, **When** a page opens, **Then** the name is
   plain text.
4. **Given** a document without a repository name, branch or commit, **When** a page opens,
   **Then** the missing part and its separator are left out and the rest reads as a sentence.
5. **Given** a 60-character repository name and a 375 px wide screen, **When** a page opens,
   **Then** the line wraps, the full name shows, and the page does not scroll sideways.
6. **Given** the header bar, **When** any page opens, **Then** it shows no "Generated …" or
   "Updated …" text.

---

### User Story 3 - The browser tab names the tool and the repository (Priority: P2)

A maintainer with several dashboards open finds the right tab by its title:
"Plan · AI Factory · ai-factory-core".

**Why this priority**: small, but it is how a tab is found among others.

**Independent Test**: open a page and read the document title.

**Acceptance Scenarios**:

1. **Given** the document of `AdamixD/ai-factory-core`, **When** the Plan page opens, **Then** the
   title is "Plan · AI Factory · ai-factory-core".
2. **Given** a document without a repository name, or before it loads, **When** a page opens,
   **Then** the title is "<page> · AI Factory".

---

### Edge Cases

- The document is still loading: the line's place is held by a one-line placeholder, so the page
  does not jump when the line arrives; the sidebar shows "AI Factory" without a mode.
- Loading fails: no line; the error state with its retry explains the failure.
- A refresh fails after a load: the line keeps the last document's values; the stale-state notice
  explains.
- The live GitHub read (US-41) feeds some panels: the line still describes the document (the
  snapshot); the panels' own labels say "live".
- A name without a slash (no owner): the tab shows the whole name.
- The not-found and route-error states: no line.
- A product's dashboard (T-86): the same bundle shows "AI Factory" in the sidebar and the product's
  repository in the line; nothing product-specific.

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: The sidebar header MUST show "AI Factory" as its name, in every language, and never
  the repository name, expanded or collapsed.
- **FR-002**: The sidebar header's second line MUST show the mode, "CI snapshot" or "Local mode"
  ("Migawka z CI" or "Tryb lokalny"), once the document has loaded, and nothing before.
- **FR-003**: Every routed page (Overview, Plan, Work in progress, Delivery, the execution card,
  Graph, Requirements, Decisions, Changes, Findings, My branch) MUST show one line under its header
  naming the repository, the branch and commit of the document, and its time: "Generated <date
  time>" for a CI snapshot, "Updated <time>" in the local mode.
- **FR-004**: The repository name in the line MUST link to the repository's address, opening a new
  tab and marked as leaving the dashboard; without an address it MUST be plain text.
- **FR-005**: A part of the line whose value the document lacks (name, branch or commit) MUST be
  left out together with its separator.
- **FR-006**: The line MUST wrap on narrow screens and MUST NOT truncate the repository name; a page
  at 375 px with a 60-character name MUST NOT scroll sideways.
- **FR-007**: While the document loads, the line's place MUST be held by a one-line placeholder;
  when loading fails, there MUST be no line.
- **FR-008**: The header bar MUST NOT show the "Generated …" / "Updated …" text any more; it keeps
  the language and colour mode switches.
- **FR-009**: The browser tab title MUST read "<page> · AI Factory · <repository name without
  owner>", or "<page> · AI Factory" without a name.
- **FR-010**: Overview MUST keep the repository name in its description.
- **FR-011**: The texts MUST exist in English and Polish; the panel source labels stay unchanged.

### Key Entities

- **Repository line**: the repository name and address, the snapshot's branch and commit, the
  mode and the time – all read from the dashboard document as it is today.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: On all 11 routed pages, the repository name appears under the page header and never in
  the sidebar header.
- **SC-002**: A 60-character repository name is shown in full on a 375 px screen with no sideways
  scroll.
- **SC-003**: The freshness of the shown state is visible on phones (today it is hidden below
  640 px).
- **SC-004**: Every browser tab title of the dashboard starts with the page and names "AI Factory".
- **SC-005**: The dashboard document and its contract are unchanged.

## Assumptions

- "Snapshot from CI" / "Local" in the brief paraphrase today's texts; they stay as they are
  (grilling Q6).
- The local mode's "Updated <time>" keeps today's meaning: when the page last loaded the document.
- The new end-to-end check at 375×812 asserts the absence of sideways scroll on every routed page;
  after review finding R1-1 (axe and the `ui` review need the narrow layout too) it also checks one
  phone state, Overview, with `checkState`, and one line without an address or a branch as a region
  – two small sets of new baselines, not a baseline size for every state. Every existing baseline
  changes (the sidebar header and the new line) and is retaken.
- Products receive the change with the dashboard bundle of the next core release (US-17).

## Sources *(mandatory)*

**Jira**: –

| Source | Reference | Used for |
|---|---|---|
| #579 | issue, 2026-12-11 | the task, its scope and acceptance criteria |
| FR-33 | requirements register, accepted | the dashboard of a repository on one `dashboard.json` |
| ADR-0062 | accepted | the dashboard application, the local mode and the CI snapshot |
| ADR-0035 | accepted | routes and the document title from the router |
| ADR-0036 | accepted | the catalogue shell and page header, left unchanged |
| ADR-0037 | accepted | the `ui` review axis and the visual baselines |
| ADR-0084 | accepted | the live read and the per-panel source labels (US-41), left unchanged |
| design/UX.md | UX-STATE-03, UX-NAV-02 | the loading placeholder and the document title |
| E7 | docs/roadmap.md, epic #379 | the epic the task belongs to (v0.4.0) |
| grilling 2026-12-11 | the coordinator as the maintainer's proxy for E7 | the decisions under Clarifications |
