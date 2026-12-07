# Feature Specification: Dashboard contract `dashboard.json`

**Feature Branch**: `feat/200-dashboard-contract`

**Created**: 2026-12-06

**Status**: Draft

**Input**: Issue #200 (type User Story, US-14 of core's roadmap, epic E3 #183). Implements the
contract part of ADR-0062 (accepted 2026-12-06, #222) for FR-33 and FR-34: a standard-library
script writes one versioned `dashboard.json` that the dashboard application (US-21, #235), its
graph tab (US-22, #236) and later the delivery metrics (US-19, #237) read. The feature-level
grilling of 2026-12-06 split US-14 into US-14 (this contract), US-21 and US-22 (#234).

## Clarifications

### Session 2026-12-06 (maintainer, feature grilling of #200)

- Q: What does the dashboard answer first? → A: Overview is the landing view: where we are (stage,
  epic, progress), what blocks (closed gates, failing pull requests), what comes next; locally a
  "My branch" card on top.
- Q: Which roadmap items does Plan show? → A: Now by default, a toggle for Next, Later and Done.
- Q: What is a collision? → A: Two kinds: a conflict (two open pull requests change the same files
  or the same spec directory; files with `merge=union` are marked as usually conflict-free) and the
  same item (two open pull requests for one issue: a planned split or duplicated work).
- Q: How is the graph's "stage" filter read? → A: By type, by horizon (Now, Next, Later, Done) and
  a toggle hiding deprecated and superseded nodes. FR, NFR, ADR and CR inherit the horizons of the
  roadmap items that cite them; spec, issue and pull request take them through the issue.
- Q: Which files are graph nodes? → A: Only the files a merged pull request that added a spec
  changed, from its squash commit, without `specs/` and union files; the full list stays in the
  pull request's details. Files that are nodes already (the roadmap, ADR files) are left out for the
  same reason as the union files.
- Q: Where do the delivery metrics go? → A: Their own items US-19 and US-20 (CR-007); this
  contract keeps the data they reuse (merged changes, review rounds) and adds no metric.
- Q: How many pull requests? → A: Three code pull requests, one item each (US-14 contract, US-21
  application, US-22 graph).

## User Scenarios & Testing *(mandatory)*

### User Story 1 - One document holds the repository's state (Priority: P1)

The dashboard application (US-21), locally or in CI, reads one JSON document with the stage, the
roadmap, the registers, the specs, the merged changes since the latest release and the open pull
requests.

**Why this priority**: every view of ADR-0062 reads it; without it there is no dashboard.

**Independent Test**: `scripts/tests/test_factory_dashboard.py` builds the document in a temporary
repository and validates it against `dashboard/dashboard.schema.json`.

**Acceptance Scenarios**:

1. **Given** a repository with a profile, a roadmap, the registers, a spec and merged pull
   requests, **When** `python3 scripts/factory_dashboard.py --json --offline` runs, **Then** it
   prints a document with `schema: 1` that the schema accepts, with the stage, every roadmap item
   with its horizon and the pull requests of its issue, every FR, NFR, ADR and CR with its status,
   every spec with its artefacts, tasks and review rounds, and the changes since the latest tag.
2. **Given** the same repository, **When** the script runs twice, **Then** both documents are
   equal apart from `generated.at` (deterministic; `SOURCE_DATE_EPOCH` fixes it).
3. **Given** a directory that is not a repository with a profile, **When** it runs, **Then** it
   exits 2 with a message, as `factory_status.py` does.

### User Story 2 - GitHub is optional (Priority: P1)

A developer without `gh`, offline or without authentication runs the script.

**Why this priority**: FR-22 and ADR-0062: GitHub reported as unavailable, never a failure.

**Independent Test**: the same test file with a `gh` stub that answers, fails or is missing.

**Acceptance Scenarios**:

1. **Given** `gh` answers, **When** the script runs, **Then** `github.available` is true and the
   document holds the open pull requests with their author, CI state, review verdict (from the
   `af-review` comment), Spec Kit artefacts and files, the open deferred-findings issues and the
   open bugs, and the repository's URL and visibility.
2. **Given** `gh` fails or is missing or `--offline`, **When** the script runs, **Then** it exits 0,
   `github.available` is false with the reason, the GitHub lists are empty and every part read
   from the repository is present.

### User Story 3 - Collisions of open pull requests (Priority: P1)

Two developers work in parallel; the dashboard warns before their pull requests collide.

**Why this priority**: the maintainer chose "z kolizjami" in the grilling of ADR-0062.

**Independent Test**: `gh` stub with three open pull requests.

**Acceptance Scenarios**:

1. **Given** two open pull requests that change the same file or the same spec directory, **When**
   the script runs, **Then** `collisions` holds the pair with kind `conflict` and the shared files
   and spec directories.
2. **Given** two that share only files with `merge=union` in `.gitattributes`, **Then** the pair
   has kind `union` and the files under `union_files`.
3. **Given** two for the same issue with no shared file, **Then** the pair has kind `same-item`
   and names the issue and its roadmap item.

### User Story 4 - The knowledge graph's nodes and edges (Priority: P1)

The graph tab (US-22) needs typed nodes and the edges computed from the IDs the documents cite.

**Why this priority**: FR-34; the trace FR → ADR → spec → pull request → files.

**Independent Test**: the same test file checks nodes, edges and horizons in a fixture.

**Acceptance Scenarios**:

1. **Given** an ADR citing an FR, a spec citing the ADR and added by a merged pull request that
   also changed a script, **When** the script runs, **Then** `graph` holds the nodes FR, ADR,
   spec, issue, pull request and file with their types, labels and statuses, and the edges
   ADR → FR (`cites`), spec → ADR (`cites`), spec → issue (`issue`), spec → pull request
   (`pull-request`), pull request → issue (`issue`) and pull request → file (`file`).
2. **Given** an ID cited in a document that is not a node of the repository (a spec-local
   `FR-001`, an unknown ADR), or an item-shaped ID in an ADR or a spec (`E3` of a design rule,
   a product's `US-04`), **Then** no edge points to it.
3. **Given** a Now item citing FR-01 and a Next item citing FR-01, **Then** the node FR-01 has the
   horizons `Now` and `Next`; the item's issue, its spec and its pull request have the item's
   horizon; a node no item reaches has none.
4. **Given** a merged pull request that changed `specs/…`, a union file, an ADR file and a script,
   **Then** only the script is a file node; a merged pull request that added no spec has no file nodes.

### User Story 5 - My branch and the next step (Priority: P2)

Locally the dashboard shows the current branch's Spec Kit step (US-21 "My branch").

**Why this priority**: ADR-0062's local mode; the data already exist in `factory_status.py`.

**Independent Test**: the document holds `status`, the unchanged `factory_status.py --json`
document of the same run.

**Acceptance Scenarios**:

1. **Given** a feature branch with spec, plan and tasks, **When** the script runs, **Then**
   `status.step`, `status.next`, `status.feature` and `status.branch` equal those of
   `factory_status.py --json` for the same repository.

### Edge Cases

- No `docs/roadmap.md`: `items` is empty and `stage` says why, as in `factory_status.py`.
- No tag: `release.latest` is null and `release.since` holds the newest changes (at most 100).
- Offline, the repository URL comes from the `origin` remote on GitHub, so links still work.
- A squash commit subject without `(#<number>)` (a direct commit) is a change without a pull
  request.
- A spec directory whose number names no issue in the roadmap still gets its issue node.
- `gh pr list` truncates at 100 open pull requests; the document says so in `github.truncated`.
- The local mode of US-21 calls the build every few seconds: the GitHub part is read through a
  cache the caller passes (the build function takes it), so `gh` is called at most once a minute.

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: `scripts/factory_dashboard.py [--json | --output FILE] [--offline] [--root DIR]
  [--mode local|snapshot]` MUST write the document `dashboard.json`, schema 1, using the Python
  standard library and `gh`, never writing in the repository (FR-33, ADR-0062).
- **FR-002**: The document MUST hold `status`, the document of `factory_status.py --json` of the
  same run (FR-22), and MUST reuse its parsing (`check_roadmap.py`, `check_review_record.py`) so
  the dashboard, the router and CI agree.
- **FR-003**: The document MUST hold the stage with its list of stages, every roadmap item with
  its horizon, FR, after, state, issue, notes, cited IDs and the pull requests of its issue
  (merged from the history of `develop`, open from GitHub).
- **FR-004**: The document MUST hold the registers (FR and NFR, ADR index with each ADR's status
  and title, CR) and every spec directory with its artefacts, task progress and review rounds
  (number, SHA, date, verdict, axes, findings per severity).
- **FR-005**: The document MUST hold the latest release (the newest `v*` tag; the release tags `main`,
  ADR-0060) and the changes of `develop` that tag does not contain, each with its type, issue, pull
  request, subject and date.
- **FR-006**: With GitHub, the document MUST hold the open pull requests (number, title, URL,
  author, branch, draft, dates, issue, roadmap item, CI state, review verdict and gate, changed
  files, spec directory and its artefacts, path), the open deferred-findings issues, the open
  bugs and the repository's URL and visibility; without it, `github.available` false with the
  reason and empty lists (FR-22).
- **FR-007**: The document MUST list collisions of open pull requests: `conflict` (shared
  non-union files or spec directories), `union` (only union files shared), `same-item` (same
  issue, nothing shared).
- **FR-008**: The document MUST hold the graph: nodes typed `requirement`, `change`, `adr`,
  `item`, `spec`, `issue`, `pull-request`, `file`, each with label, status, horizons and a link
  or path; edges `cites`, `after`, `issue`, `pull-request`, `file` computed from cited IDs and the
  history, only between existing nodes; roadmap item IDs are cited only by the roadmap, the
  registers and pull request titles (FR-34). The product node types of FR-34 (data-model
  entities, the API contract) come when products receive the dashboard (US-17).
- **FR-009**: `dashboard/dashboard.schema.json` (JSON Schema 2020-12) MUST describe schema 1, and
  a test MUST validate the built document against it (ADR-0062 Confirmation).
- **FR-010**: `docs/tech.md`, `docs/structure.md` and `docs/GLOSSARY.md` MUST describe the
  contract and the script.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: `python3 -m unittest discover -s scripts/tests -p 'test_*.py'` passes, including the
  new tests for every acceptance scenario above.
- **SC-002**: on core itself `python3 scripts/factory_dashboard.py --json` exits 0 and the schema
  accepts its output (online and `--offline`) in under 5 seconds offline.
- **SC-003**: `check_doc_ids.py`, `check_roadmap.py` and `check_spec_artifacts.py` pass.

## Sources *(mandatory)*

| Source | Reference | Used for |
|---|---|---|
| Maintainer | feature grilling of #200, 2026-12-06 (this session) | views, collisions, graph filters and files, split, metrics as US-19/US-20 |
| ADR-0062, FR-33, FR-34 | `docs/adr/`, `docs/requirements/requirements.md` | the contract and its content |
| FR-22, ADR-0033 | `scripts/factory_status.py`, `skills/af-factory/references/status.md` | the embedded state, GitHub unavailable as data |
| #234 | docs pull request | US-19 to US-22, FR-35, FR-36, CR-007 |
| JSON Schema 2020-12 | https://json-schema.org/draft/2020-12 | the schema format |
