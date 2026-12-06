# Feature Specification: Dashboard graph tab

**Feature Branch**: `feat/236-dashboard-graph`

**Created**: 2026-12-06

**Status**: Draft

**Input**: Issue #236 (type User Story, US-22 of core's roadmap, epic E3 #183). Implements the
knowledge graph tab of ADR-0062 (accepted 2026-12-06) for FR-34 in the dashboard application of
US-21 (#235, `dashboard/`), on the graph that the contract of US-14 (`dashboard.json`, #241)
already holds: the neighbourhood of a node, filters by type, horizon and status, a search, a
details panel and the trace view FR → ADR → spec → pull request → files. Includes the deferred
finding #249 (R7-1 of #247): the test document of the application is rebuilt from its synthetic
repository with current requirement IDs.

## Clarifications

### Session 2026-12-06 (maintainer, feature grilling of #200)

- Q: How is the graph's "stage" filter read? → A: By type, by horizon (Now, Next, Later, Done) and
  a toggle hiding deprecated and superseded nodes. FR, NFR, ADR and CR inherit the horizons of the
  roadmap items that cite them; spec, issue and pull request take them through the issue.
- Q: Which files are graph nodes? → A: Only the files a merged pull request that added a spec
  changed, without `specs/` and union files; the full list stays in the pull request's details.

### Session 2026-12-06 (maintainer, feature grilling of #236)

- Q: How are files shown, when core's graph has 786 file nodes and one pull request changes up to
  176 files? → A: The type "file" is off by default in the neighbourhood (it can be switched on);
  the trace view draws files, but more than 40 files of one pull request collapse into one node
  "N files"; the details panel of a pull request always lists every file.
- Q: How deep is the default neighbourhood? → A: One step, with a switch to two steps; the choice
  is kept in the URL.
- Q: How does the trace view work? → A: One picture in layers from left to right – requirement or
  change request → ADR → spec → pull request → files – with everything upstream (where the
  selected node came from) and downstream (where it went) of the selected node at once; roadmap
  items and issues are not part of the trace.
- Q: What does the horizon filter do with nodes that have no horizon (files, issues without an
  item, ADRs no item cites)? → A: They always pass; the filter hides only nodes that have horizons
  of which none is chosen.

## User Scenarios & Testing *(mandatory)*

### User Story 1 - The neighbourhood of a node (Priority: P1)

The maintainer opens the Graph tab and sees the neighbourhood of the work at hand: locally the
roadmap item of the current branch, otherwise the current epic. Selecting another node moves the
neighbourhood to it.

**Why this priority**: FR-34's default view; a graph of everything is unreadable (ADR-0062).

**Independent Test**: unit tests of `src/features/graph/` and `e2e/graph.spec.ts`.

**Acceptance Scenarios**:

1. **Given** the local mode on the branch of issue #4, whose roadmap item is US-04, **When** the
   Graph tab opens, **Then** US-04 is selected and the picture holds US-04 and its neighbours one
   step away (FR-90, ADR-0001, issue #4, T-05, US-06, CR-001), coloured by type, bordered by
   status, with a legend of the types.
2. **Given** a snapshot, or a branch without an item, **Then** the current epic (E3) is selected.
3. **Given** the depth switch is set to two steps, **Then** the neighbours of the neighbours join
   the picture and the URL keeps `depth=2`; a URL naming a node opens the tab on that node.
4. **Given** a node is activated in the picture or in the list of shown nodes, **Then** it becomes
   the selected node and the URL names it.
5. **Given** a URL naming a node that does not exist, **Then** the page says so and offers the
   default node.

### User Story 2 - Filters and search (Priority: P1)

**Independent Test**: unit tests of the graph's filters and `e2e/graph.spec.ts`.

**Acceptance Scenarios**:

1. **Given** the tab opens, **Then** every type except "file" is shown and deprecated, superseded
   and rejected nodes are hidden; FR-91 (deprecated) is not in the picture.
2. **Given** the type "file" is switched on, **Then** files in the neighbourhood are drawn.
3. **Given** only the horizon Next is chosen, **Then** nodes whose horizons are all Now disappear,
   nodes without a horizon stay, and the selected node always stays.
4. **Given** the search "formulas", **Then** matching nodes are offered by ID, label and title, and
   choosing one selects it.
5. **Given** filters that hide every neighbour, **Then** the picture shows the selected node alone
   and says how many neighbours the filters hide.

### User Story 3 - Details of a node (Priority: P1)

**Independent Test**: unit tests of the details panel and `e2e/graph.spec.ts`.

**Acceptance Scenarios**:

1. **Given** ADR-0001 is selected, **Then** the details panel shows its ID, type, title, status,
   horizons, a link to its file in the repository and its neighbours grouped by the kind of edge
   and direction ("cites", "cited by", …), each one selectable.
2. **Given** a merged pull request is selected, **Then** the panel lists every file its squash
   commit changed (including `specs/` and union files) and links the pull request on GitHub; an
   open pull request lists the files GitHub reports.

### User Story 4 - The trace view (Priority: P1)

The maintainer asks "where did this come from and where did it go": from a requirement to its
decisions, specs, pull requests and changed files, or back from a file to its requirement.

**Why this priority**: FR-34's trace; ADR-0062's "where did this come from".

**Independent Test**: unit tests of the trace and `e2e/graph.spec.ts`.

**Acceptance Scenarios**:

1. **Given** FR-90 is selected, **When** the trace view opens, **Then** the picture shows FR-90,
   ADR-0001, the specs that cite them, their pull requests and the files in layers from left to
   right.
2. **Given** the file `scripts/formulas.py` is selected, **Then** the trace shows upstream the
   pull request, its spec, the ADR and the requirement.
3. **Given** a pull request in the trace with more than 40 files, **Then** its files are one node
   "N files"; selecting it lists them in the details panel.
4. **Given** a roadmap item or an issue is selected, **Then** the trace view says that a trace
   starts at a requirement, change request, ADR, spec, pull request or file.

### User Story 5 - The test document from its source (Priority: P2)

**Independent Test**: `python3 -m unittest discover -s scripts/tests -p 'test_factory_dashboard.py'`.

**Acceptance Scenarios**:

1. **Given** the synthetic repository of `scripts/tests/test_factory_dashboard.py`, **When** the
   fixture test runs with the update switch, **Then** it writes
   `dashboard/src/test/dashboard.fixture.json` with the IDs FR-90, FR-91 and NFR-90; **When** it
   runs without the switch, **Then** it fails if the committed fixture differs.

### Edge Cases

- A graph of a thousand nodes: only the neighbourhood or trace is laid out, never the whole graph.
- The layout is deterministic, so the visual baselines are stable.
- The canvas is not readable by assistive technology: the shown nodes are also a keyboard-operable
  list grouped by type, and the canvas has a text summary.
- Cytoscape.js is loaded only with the Graph tab; the other views do not pay for it.
- The colours of the types and statuses come from the organisation tokens in both themes.

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: The dashboard MUST have a Graph tab drawn with Cytoscape.js 3.35.0 (MIT) that shows
  the neighbourhood (one step by default, two on demand) of the selected node of `graph`; the
  default node is the current branch's roadmap item locally, otherwise the current epic.
- **FR-002**: The selection, depth, types, horizons, the status toggle, the view (neighbourhood or
  trace), the selected group of collapsed files and nothing else MUST live in the URL.
- **FR-003**: It MUST filter by type (file off by default), by horizon (nodes without horizons
  pass) and hide deprecated, superseded and rejected nodes by default; the selected node is never
  hidden.
- **FR-004**: It MUST offer a search over ID, label and title that selects a node.
- **FR-005**: It MUST show a details panel with the node's fields, links (GitHub, file in the
  repository) and neighbours by edge kind and direction; for a pull request every changed file.
- **FR-006**: It MUST offer the trace view in layers requirement or CR → ADR → spec → pull request
  → file, upstream and downstream of the selected node at once, collapsing more than 40 files of
  one pull request into one node.
- **FR-007**: The colour MUST be the node's type and the border its status (ADR-0062), from the
  organisation tokens, with a legend; the shown nodes MUST also be a keyboard-operable list.
- **FR-008**: The fixture MUST be generated from the synthetic repository of
  `scripts/tests/test_factory_dashboard.py` with current IDs, and a test MUST fail when it drifts
  (#249).
- **FR-009**: `docs/tech.md` MUST name Cytoscape.js and the graph tab; the roadmap item US-22
  moves through `af-roadmap`.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: In `dashboard/`, `npm run lint`, `npm run typecheck`, `npm test`, `npm run build` and
  `npm run e2e` pass; the graph's baselines are rendered in the pinned container.
- **SC-002**: `python3 -m unittest discover -s scripts/tests -p 'test_*.py'` passes.
- **SC-003**: On core's own `dashboard.json` (about 1 200 nodes), opening the tab and changing the
  selection draws at most the neighbourhood, not the whole graph.
- **SC-004**: The dashboard workflow's jobs pass on this pull request.

## Sources *(mandatory)*

| Source | Reference | Used for |
|---|---|---|
| Maintainer | feature grilling of #200 and of #236, 2026-12-06 | filters, files, depth, trace, horizons |
| ADR-0062, FR-34 | `docs/adr/`, `docs/requirements/requirements.md` | the graph tab and the trace |
| ADR-0036, ADR-0037, design/UX.md | `docs/adr/`, `design/` | catalogue, UX rules, `ui` review, baselines |
| Spec 200 (#241), spec 235 (#247) | `specs/200-dashboard-contract/`, `specs/235-dashboard-app/` | the contract's graph, the application |
| Deferred findings #249 | GitHub issue #249 (R7-1 of #247) | the fixture's source |
| Cytoscape.js | https://js.cytoscape.org, npm `cytoscape@3.35.0` (MIT, checked 2026-12-06) | drawing, layouts |
