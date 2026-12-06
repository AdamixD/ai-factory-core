---
status: accepted
date: 2026-12-06
decision-date: 2026-12-06
deciders: Adam Dąbkowski
supersedes:
superseded-by:
---
# ADR-0062 Dashboard v0: a core tool on a `dashboard.json` contract, with a live local mode, a CI snapshot and a typed knowledge graph

## Context and Problem Statement
FR-08 asks for a work status dashboard and FR-09 for a knowledge graph per
repository; both rows name tools (Pages, graphify, Mermaid) chosen in the
design vault on 2026-11-28 before the state of a repository was data. Since
then `scripts/factory_status.py --json` (FR-22, ADR-0033) prints the stage,
the gates, the branch's feature and its next step; `docs/roadmap.md` (FR-31,
ADR-0044) holds the plan; the register, the change requests and the ADR index
hold the decisions, and their IDs are cited everywhere and checked in CI
(`Document IDs`). Roadmap item US-14 (#200) waited with the state
`needs-clarification` for the scope of v0, where it is published, the graph
tool and when graphify comes back.

Facts (GitHub documentation, read 2026-12-06): on GitHub Free, Pages is
available in public repositories only; on Pro and Team a Pages site of a
private repository is public, and access control for Pages needs an
organisation on GitHub Enterprise Cloud. The repositories stay public until the
pilot ends (ADR-0061). The closing pilot has two developers working in
parallel (blade-maker).

A graph of every node and link (as an Obsidian global graph) is unreadable; a
static Mermaid diagram becomes the same tangle beyond a few dozen nodes.

What does dashboard v0 show, what is it built with, where is it published, how
do products get it, and what is the knowledge graph?

## Decision Drivers
- Answer three questions about a repository: where are we, what blocks us,
  what comes next – for one developer locally and for a team.
- Reuse the state that is already data; no own database, server or login.
- Nothing published that a private repository would leak.
- A graph that stays readable as the repository grows.
- Products receive it from core like the rest of the platform, without Node.
- Core's own UI standard applied to a real application of core.

## Considered Options
1. A core tool on a versioned `dashboard.json` contract: a React application on
   core's design system with a live local mode and a CI snapshot, Pages only
   for public repositories, a typed knowledge graph in Cytoscape.js, shipped to
   products as a release asset
2. A static page without Node (HTML, plain JavaScript and a vendored graph
   library), built by a standard-library script
3. A fourth pilot product "dashboard" through the full product process
4. GitHub Projects as the only dashboard and a Mermaid diagram of IDs
5. A hosted service with a server, a database, webhooks and a login

## Decision Outcome
Chosen option: "1", because it turns the data the repository already has into
one contract, gives a developer the live state locally and the team a snapshot
minutes after each change, and keeps the graph readable by showing a typed
neighbourhood instead of everything.

**Contract.** A standard-library script in core (like `factory_status.py`)
writes `dashboard.json`, versioned by a `schema` field, from
`factory_status.py --json`, `docs/roadmap.md`, the requirements register, the
change requests, the ADR index, the open deferred review findings, the specs
and GitHub (issues, pull requests, checks, review verdicts). It also holds the
graph's nodes and edges. GitHub is reported as unavailable instead of failing,
as in FR-22.

**Views** (one application):
- Overview: the stage (KM or P0–P5) and its gate, the closed gates (such as
  `clarification-due`, `deferred-findings`), the next steps, the latest release
  and the changes since it.
- Plan: the roadmap as a board (planned, ready, in-progress, done) with links
  to issues and pull requests.
- Work in progress: open pull requests with their CI state, review verdict,
  author and Spec Kit artefacts (spec, plan, tasks), and **collisions** – two
  open pull requests that change the same files or the same spec.
- Registers: FR and NFR, ADR and CR with their statuses, and the open deferred
  review findings, as tables.
- Graph: a tab (below).
- My branch, in the local mode only: the current branch and feature, its Spec
  Kit step (specify, clarify, plan, tasks, implement, review, merge), the
  artefacts present, the review round and the next command, from
  `factory_status.py` (`step`, `next`).

**Application.** React on core's design system (catalogue v1, the UX standard
of ADR-0036, the organisation tokens), reviewed with the `ui` axis
(ADR-0037); core applies its own UI standard to itself.

**Two modes.**
- Local, live: `factory dashboard` starts a small standard-library server that
  serves the application and recomputes `dashboard.json`. The page refreshes
  itself: the local state (git, files, the Spec Kit step) about every 5
  seconds while the tab is visible, GitHub data at most every 60 seconds from
  a cache, within GitHub's API rate limit. No file watcher.
- CI snapshot: a workflow builds the application with `dashboard.json` on a
  push to `develop` or `main`, when a pull request opens, updates or closes,
  and on demand; no schedule.

**Publication.** The snapshot is published to GitHub Pages only from a public
repository. A private repository never publishes to Pages; its snapshot is a
workflow artefact and the local mode. The rule follows the repository's
visibility, not the GitHub plan.

**Knowledge graph** (FR-34), a tab of the dashboard, drawn with Cytoscape.js
(MIT) used directly:
- typed nodes: FR and NFR, CR, ADR, spec, roadmap item, issue or pull request,
  and in products the data model's entities and the API contract; files only
  where the link means something (a spec to the files its pull request
  changed), not every Markdown link;
- edges computed from the IDs the documents cite;
- the colour is the type, the border the status;
- by default only the neighbourhood of the selected node (one or two steps),
  with filters by type and stage, a search, a details panel with links, and a
  trace view that answers "where did this come from": FR → ADR → spec → pull
  request → files.

A code graph (graphify or code-review-graph) is not part of v0 nor of the
pilot. It comes back as its own decision after the pilot (stage KM5), and only
when review needs the blast radius of code changes; the tools are compared on
that day.

**Distribution to products.** At each release core builds the application into
a static bundle and attaches it to the GitHub Release as an asset (ADR-0060).
The sync pull request (US-13) fetches the bundle of the version in
`factory.lock` and checks its SHA-256, recorded in the lock. Products need no
Node for the dashboard.

**Scope by stage.**
- KM3 (release `v0.2.0`, US-14): the contract with the graph's edges, and the
  repository view in core with all views, the local mode and the CI snapshot
  on Pages.
- After US-13: distribution to products.
- Before the closing pilot (blade-maker): the aggregated AI Factory view – the
  stage of core and of each product, the core version in each product's
  `factory.lock`, pending sync pull requests and closed gates.

**Requirements.** FR-33 and FR-34 replace FR-08 and FR-09 without tool names;
the maintainer deprecates the old rows.

### Consequences
- Good: one contract feeds the local mode, the snapshot, the graph and later
  the aggregated view; its schema is testable like `factory_status.py --json`.
- Good: a developer sees their Spec Kit step live; the team sees a snapshot
  minutes after each change; two developers see collisions.
- Good: the graph stays readable at any size; the trace view connects a
  requirement to the code.
- Bad: core gains a React application and with it the `react` stack's checks
  in its CI (end-to-end, axe, visual baselines) – the heaviest CI job type
  (free while core is public, ADR-0061).
- Bad: a release now builds and attaches a bundle, and the sync gains a
  download with a checksum.
- Bad: no live team view; the snapshot lags a change by the CI run.
- Neutral: vault:ADR-0011 (proposed) chose Pages, graphify and Mermaid; this
  ADR decides the same question in core.

### Confirmation
- The `dashboard.json` schema has a test like `factory_status.py --json`; CI
  fails on a contract the application cannot read.
- US-14 acceptance: the dashboard shows the stage, the epic, the items and
  their pull requests for core, the graph's neighbourhood and
  trace views work, and `factory dashboard` shows the current branch's Spec Kit
  step without a reload.
- Review: the workflow publishes to Pages only when the repository is public;
  the application passes the `ui` axis.

## Pros and Cons of the Options

### 1. Core tool on a contract, React, live local mode, CI snapshot, typed graph
- Good: everything above; the contract decouples data from the view.
- Bad: the largest of the options: about five to six roadmap items in all.

### 2. Static page without Node
- Good: no new stack in core; cheaper CI; quicker to build.
- Bad: no design system and no UI gates; the graph's interactions written by
  hand; core's UI standard stays untested on core.

### 3. A fourth pilot product
- Good: exercises the whole process once more.
- Bad: a platform tool with no business value through P0–P5; weeks for a
  view; it would not ship to products as part of core.

### 4. GitHub Projects and a Mermaid diagram
- Good: almost no code.
- Bad: no Spec Kit steps, gates or registers; Mermaid is unreadable at scale
  and not interactive.

### 5. A hosted service
- Good: a live team view.
- Bad: hosting, authentication and upkeep for one maintainer; revisit after
  the pilot if the team grows.

## More Information
- Accepted by the maintainer on 2026-12-06 ("Akceptuję wszystko") after the decision
  merged as `proposed` in #220 (issue #135); acceptance recorded in issue #221.
- Decided by the maintainer on 2026-12-06 in the epic-level grilling of US-14
  (issue #200), after a proposal of the coordinating session, critiqued in the
  grilling: functions with collisions ("Tak, z kolizjami"), React and the design
  system, scope by stage ("KM3: kontrakt + widok repo"), Cytoscape and graphify
  later, Pages only for public repositories, a release asset with SHA-256 in
  the lock, the local "My branch" view with automatic refresh.
- GitHub documentation (read 2026-12-06):
  https://docs.github.com/en/get-started/learning-about-github/githubs-plans,
  https://docs.github.com/en/pages/getting-started-with-github-pages/what-is-github-pages.
- Cytoscape.js: https://js.cytoscape.org (MIT), version 3.35.0 of 2026-11-10 on npm (checked 2026-12-06); pinned when
  US-14 starts.
- Related: FR-22, FR-31, FR-33, FR-34; ADR-0033, ADR-0036, ADR-0037, ADR-0044,
  ADR-0054, ADR-0060, ADR-0061; roadmap US-13, US-14.
- The maintainer's design vault holds vault:ADR-0011 (proposed) on the same question;
  core decides it here.
