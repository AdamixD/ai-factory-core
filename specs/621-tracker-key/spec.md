# Feature Specification: The external tracker's ticket key next to items, issues and pull requests (#621)

**Feature Branch**: `feat/621-tracker-key`

**Created**: 2026-12-11

**Status**: Draft

**Input**: Task T-96 #621 (E9): with `external-tracker: jira`, the dashboard shows each item's, issue's and
pull request's Jira key (for example `AF-195`) as a link to the ticket, next to the owning item and epic
that T-95 (#620) adds. CI makes no call to Jira (FR-49): the Ref → key map lives in the bot's register, and
the bot's report artifact `tracker-sync-report` has no map today. The maintainer's Jira feedback of
2026-12-11.

## Clarifications

### Session 2026-12-11 (af-grilling; answered by the coordinator session as PO proxy while the maintainer was away, every recommendation accepted)

- Q: What does the bot's report carry? → A: `tracker_sync.py` adds `tickets: {ref: {key, state}}` to the
  JSON report of modes `project` and `full` (a dry-run too), from the whole register after the run, not only
  the Refs this run examined; an entry without a key is left out; `bootstrap` and error reports have no
  `tickets`.
- Q: What does the dashboard contract carry? → A: The build strips the repository prefix and keys the map by
  the dashboard's own labels – `T-96`, `E9`, `US-55`, `#619`, the values T-95 names items and epics with;
  entries of another repository's register are dropped. `dashboard.json` gets `tracker: null` without a
  tracker, else `{kind: "jira", site, project, tickets: {label: {key, state}}, available, reason, run}` with
  `run` `{number, url, updated}` or null; additive, schema stays 2.
- Q: Where does the key show? → A: Next to every item and epic T-95 renders: Work's and Delivery's owner
  cells and the execution card's badges. A pull request's key is its item's key (a pull request has no ticket
  of its own); a Bug without a roadmap row has its own ticket under `#N`. Plan's cards (US-55's file) and
  Overview (T-100's) are not touched; the key on Plan's cards is a follow-up after US-55, named in the pull
  request, with no issue opened.
- Q: How does the key look? → A: Muted monospace text right after the item's or epic's ID, a link to
  `https://<site>/browse/<KEY>` named "Jira ticket <KEY>" for screen readers; no colour, no Jira logo (the
  maintainer's #621 comment on the colour budget, 2026-12-11). It is built once, in the owner view T-95 adds,
  so every owner cell gets it.
- Q: Is the ticket's state shown? → A: No; it is in the contract only (the state rule belongs to US-55).
- Q: Which run's report is read? → A: The selection of Bug #619 in `tracker_read.py` (the newest finished run
  of the bot – event `issues`, `schedule` or `workflow_dispatch` – that was not cancelled, ADR-0110), extended
  to return the report's tickets. Only that newest bot run is read: when its report has no `tickets`
  (bootstrap, an error, a bot older than this change), the map is unavailable with that reason; no walking
  back to older runs.
- Q: Where do the site and the project come from? → A: From the profile (`.factory/factory.yaml`); a report
  of another project gives no keys and says so.
- Q: What does the page show when the map is unavailable? → A: The keys are absent and Work and Delivery
  show one line "Jira keys: <reason>" in the existing unavailable-data notice style; nothing else on the
  page changes.
- Q: Does the local mode read the report? → A: Yes, at most every 10 minutes like the delivery reads;
  `--offline` never reads it (reason "offline").
- Q: Which records? → A: ADR-0116 (proposed, short; refines ADR-0062 and ADR-0078): the dashboard reads the
  Ref → key map from the bot's report artifact, never from Jira. No CR and no FR text change (FR-33, FR-49
  cover it). `docs/tech.md` and `docs/runbooks/jira-overlay.md` get a line; the managed scripts reach the
  products in one sync; no workflow change (the snapshot job already has `actions: read`).

## User Scenarios & Testing *(mandatory)*

### User Story 1 - See each pull request's Jira ticket (Priority: P1)

A maintainer of a repository with `external-tracker: jira` opens Work or Delivery and sees, right after each
pull request's item and epic, the Jira key of that item and that epic. Clicking a key opens the ticket in
Jira. The maintainer no longer looks up the ticket by hand to talk with a Jira-side colleague.

**Why this priority**: It is the whole point of the item: the link between the dashboard and Jira.

**Independent Test**: Build the dashboard of a repository with the overlay on and a bot report holding
tickets; Work's and Delivery's rows show the keys as links to `https://<site>/browse/<KEY>`.

**Acceptance Scenarios**:

1. **Given** core with the overlay on and a bot report that registers Bug #619 as `AF-195`, **When** the
   maintainer opens Delivery, **Then** the row of #619's merged pull request shows `AF-195` after `#619`,
   linking to `https://<site>/browse/AF-195`.
2. **Given** an open pull request of T-96 whose epic is E9, both registered, **When** the maintainer opens
   Work, **Then** the Item cell shows `T-96` with T-96's key and the Epic cell `E9` with E9's key.
3. **Given** an item that the report does not register, **When** its row is shown, **Then** the item's ID
   stands alone, without a key and without a placeholder.
4. **Given** the execution card of a pull request, **When** it is opened, **Then** its item and epic badges
   show the same keys.

---

### User Story 2 - Know why keys are missing (Priority: P1)

When the overlay is on but the map cannot be read – no finished bot run, an expired or missing artifact, a
report without tickets, a report of another project, GitHub unavailable, offline – the maintainer sees one
line on Work and on Delivery that says why, and the rest of the page is unchanged.

**Why this priority**: An expired or missing artifact must never empty the page silently (the issue's
acceptance criterion).

**Independent Test**: Build the dashboard with the overlay on and no readable report; Work and Delivery show
"Jira keys: <reason>" and every other part of the page as before.

**Acceptance Scenarios**:

1. **Given** the overlay on and the newest bot run's artifact expired, **When** the dashboard is built,
   **Then** `tracker.available` is false with the reason, and Work and Delivery show the line with it.
2. **Given** the newest bot run was a `bootstrap`, **When** the dashboard is built, **Then** the reason says
   the report has no tickets.
3. **Given** `--offline`, **When** the dashboard is built, **Then** no run or artifact is read and the
   reason is "offline".

---

### User Story 3 - No tracker, no change (Priority: P1)

A repository without the overlay (`external-tracker: none` or absent) sees no key, no line about keys, and
its build reads no run or artifact; its `dashboard.json` differs only by `tracker: null`.

**Why this priority**: FR-49: without the overlay nothing touches the tracker; products without Jira must
not pay for it.

**Independent Test**: Build the dashboard of a repository with `external-tracker: none`; `tracker` is null,
no `gh run` call is made, and the pages look as before.

**Acceptance Scenarios**:

1. **Given** `external-tracker: none`, **When** the dashboard is built, **Then** `tracker` is null and no
   workflow run or artifact is read.
2. **Given** `tracker: null`, **When** Work or Delivery is opened, **Then** no key and no line about keys
   appears.

---

### User Story 4 - The bot's report carries the key map (Priority: P1)

The bot's JSON report of a `project` or `full` run lists every registered ticket of the repository with its
key and the state the bot last set, so readers of the report (the dashboard) never ask Jira.

**Why this priority**: Without it the dashboard has no map to read.

**Independent Test**: Run `tracker_sync.py --mode project --json` against the test fakes; the report has
`tickets` with every registered Ref, its key and its state.

**Acceptance Scenarios**:

1. **Given** a register with rows, Bugs and intakes, **When** a `project` run ends, **Then** the report's
   `tickets` lists each of them, including those the run did not examine.
2. **Given** a dry-run that would create a ticket, **When** it ends, **Then** that Ref is not in `tickets`
   (it has no key yet).
3. **Given** a `bootstrap` run or a run that stops on an error, **When** it ends, **Then** its report has no
   `tickets`.

---

### Edge Cases

- A register entry of another repository (a Ref whose prefix is not this repository) is dropped from the
  contract.
- A Ref the dashboard does not show (an intake issue, an item no longer on the roadmap) stays in the map but
  is never rendered.
- A report whose target project differs from the profile's project: no keys, the reason names both.
- A key that does not look like a Jira key (`<PROJECT>-<n>`) is dropped from the contract.
- A pull request without an issue ("–") or one only the next snapshot knows ("–, next snapshot") shows no
  key.
- A newer bot run is still running: the newest finished one is read; a cancelled run is skipped.
- The map is available but empty (nothing registered yet): no keys and no line (it is not an error).

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: The bot's JSON report of modes `project` and `full` MUST contain `tickets`, a map of every Ref
  in the repository's register after the run that has a key, to its key and the state the bot last set (or
  null); reports of `bootstrap` and of an error MUST NOT contain it.
- **FR-002**: The dashboard build MUST, with `external-tracker: jira` and not offline, read the report of
  the newest finished bot run that was not cancelled (the selection of #619) and nothing else to learn the
  keys; it MUST NOT call Jira.
- **FR-003**: Without `external-tracker: jira` the build MUST read no workflow run and no artifact and MUST
  write `tracker: null`.
- **FR-004**: With the overlay on, `dashboard.json` MUST contain `tracker` with the kind, the profile's site
  and project, the tickets keyed by the dashboard's labels (`<row ID>` or `#<issue>`) of this repository
  only, whether the map is available, the reason when it is not, and the run it was read from.
- **FR-005**: The map MUST be unavailable, with a reason a person can act on, when no bot run is found, the
  artifact cannot be downloaded or read, the report has no `tickets`, the report's project is not the
  profile's, GitHub cannot be read, or the build is offline.
- **FR-006**: Work's and Delivery's item and epic cells and the execution card's item and epic badges MUST
  show the key of a registered item or epic right after its ID, as a link to `<site>/browse/<KEY>` named
  "Jira ticket <KEY>" for assistive technology, in muted monospace text without colour or logo.
- **FR-007**: An item or epic without a key MUST show as before, with no placeholder.
- **FR-008**: With the overlay on and the map unavailable, Work and Delivery MUST show one line
  "Jira keys: <reason>"; with `tracker: null` or an available map, no such line.
- **FR-009**: The local mode MUST read the report at most once per 10 minutes.
- **FR-010**: The contract change MUST be additive (schema 2) and the contract's schema file MUST describe
  `tracker`.

### Key Entities

- **Ticket map (report)**: Ref (`<owner>/<repo>/<row ID>` or `<owner>/<repo>#<N>`) → key and last state set
  by the bot; part of the bot's report artifact.
- **Tracker (contract)**: kind, site, project, tickets by dashboard label, availability, reason, source run.
- **Owner reference**: T-95's item or epic of an issue or pull request, named by its label; the key is looked
  up by that label.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: On core, #619's row shows `AF-195` linking to `https://<site>/browse/AF-195`.
- **SC-002**: With `external-tracker: none`, zero workflow runs or artifacts are read and the document
  differs from today's only by `tracker: null`.
- **SC-003**: In every unavailable case of FR-005, Work and Delivery still show all their rows, and the line
  names the reason.
- **SC-004**: The page makes zero calls to Jira and the build makes zero calls to Jira.
- **SC-005**: Products get the key with one product sync (the managed scripts and the bundle), with no
  workflow change.

## Assumptions

- T-95 (#620, PR #659) is merged before implementation: its `issues` list, owner references and owner view
  are the places the key attaches to.
- Bug #619's run selection in `tracker_read.py` stays the one way to find the bot's latest report.
- The dashboard snapshot job already has `actions: read`, which lists runs and downloads artifacts.
- The report artifact keeps GitHub's retention; when it expired the map is unavailable until the next bot
  run (at most a working day, given the schedule).
- Plan and Overview are left to US-55 and T-100; the key on Plan's cards is a follow-up.

## Sources *(mandatory)*

**Jira**: –

| Source | Reference | Used for |
|---|---|---|
| #621 | issue body and comments, 2026-12-11 | scope, acceptance criteria, the look (muted mono, no colour, no logo) |
| #620 | T-95, PR #659 branch `feat/620-owning-item-filters`, 2026-12-11 | the owner references and owner view the key attaches to |
| #619 | `tracker_read.py` `read_report`, develop `b76ff9b4` | the selection of the newest bot run |
| FR-33 | requirements register | the dashboard contract and pages |
| FR-37 | requirements register | the execution card |
| FR-49 | requirements register | no call to Jira without the overlay; the bot is the one writer |
| FR-57 | requirements register | the agent side reads the bot's report |
| ADR-0062 | accepted | `dashboard.json` contract, local and snapshot modes |
| ADR-0078 | accepted | Jira as an overlay written by one bot |
| ADR-0079 | accepted | Refs and the register |
| ADR-0110 | accepted | which tracker-sync runs are the bot's |
