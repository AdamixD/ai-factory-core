# Feature Specification: Task tickets wait for deployment (#491)

**Feature Branch**: `feat/491-task-tickets-wait-for-deployment`

**Created**: 2026-12-10

**Status**: Draft

**Input**: Task #491, roadmap item T-72 of epic E8 (#414). `tracker-sync` makes the ticket of a
`T-` row in state `done` Done "without code" whatever its issue (ADR-0081, spec 429 FR-006), so a
Task merged into `develop` but not released shows Done; the core dry-run of 2026-12-10 projected
the unreleased Tasks T-56, T-57, T-59 and T-65 to Done while the Stories and Bugs of the same
period went to Ready for Deployment. ADR-0094 (proposed) makes a merged pull request the
criterion instead of the type, and makes an Epic whose row is `done` wait for its items.

## Clarifications

### Session 2026-12-10 (the maintainer, feature grilling of #491)

- Q: What decides the ticket of a `T-` row in state `done`? → A: its issue's last merged pull
  request into `develop` or `main` (the pull requests of the issue as ADR-0081 defines them): only
  on `develop` → Ready for Deployment; an ancestor of `main` → Done with the fixVersion; before the
  first `v*` tag → Done. The row stands in for the closed issue, so the issue's open or closed
  state does not matter (the release Task's issue closes only after the tag, ADR-0076). Without a
  merged pull request the row stays Done without code.
- Q: Does a docs-only pull request count as code? → A: yes; every merged pull request counts and
  the bot reads no diff.
- Q: How does an Epic whose `E` row is `done` behave? → A: Done only when none of its items is in
  Ready for Deployment; until then Ready for Deployment. "Every item Done → the Epic Done" stays.
- Q: What happens to tickets already Done? → A: they stay Done (Done is monotonic, ADR-0081); no
  migration; the runbook names the transitional difference.
- Q: Where does the work go, and is it breaking? → A: T-72 under E8 (#414), a Task issue; FR-49's
  text is unchanged; ADR-0094 is `proposed` and refines ADR-0081 (it replaces only "Done without
  code" for `T-` and `E` rows); not breaking under ADR-0074 – `bootstrap` already requires the 10
  states for every issue type, so a product's Jira needs nothing new.
- Q (found in the read-only projection of core during implementation): after a patch release
  after a hotfix (ADR-0085) the release Task's release-prep pull request stays on `develop` while
  the tag stands on `main`; T-62 (v0.3.5) would wait until v0.4.0 and get its fixVersion. Is that
  accepted? → A: yes, no exception: Done means the commit is on `main`; the runbook names the case.

## User Scenarios & Testing *(mandatory)*

### User Story 1 - A Task with merged work waits for the release (Priority: P1)

A product owner reads the product's Jira. A Task whose work merged into `develop` shows Ready for
Deployment, as a Story does, and turns Done with the release's fixVersion once the work is on
`main`.

**Why this priority**: a Done ticket for unreleased work tells the product owner that it is live;
this is the defect the dry-run showed.

**Independent Test**: compute the tickets of a roadmap with a `T-` row `done` whose issue has a
merged pull request, with the merge commit on `develop` only, then on `main`.

**Acceptance Scenarios**:

1. **Given** a `v*` tag exists and a `T-` row `done` whose issue's last merged pull request is only
   on `develop`, **When** the bot computes the tickets, **Then** the Task's ticket is Ready for
   Deployment, with no resolution and no fixVersion.
2. **Given** the same row and that pull request's merge commit an ancestor of `main`, **When** the
   bot computes the tickets, **Then** the ticket is Done, resolution Done, with the fixVersion of
   the earliest `v*` tag containing the merge commit.
3. **Given** the same row and its issue still open (the release Task), **When** the bot computes
   the tickets, **Then** the result is the same as with a closed issue.
4. **Given** no `v*` tag yet, **When** the bot computes a `T-` row `done` with a merged pull
   request, **Then** the ticket is Done.

---

### User Story 2 - A Task without code stays Done at once (Priority: P1)

A Task that ended without a pull request (a decision, a setting, a trial recorded elsewhere)
stays Done when its row is `done`.

**Why this priority**: the rule must not hold back work that never ships.

**Independent Test**: compute a `T-` row `done` whose issue has no merged pull request into
`develop` or `main`, and one without an issue.

**Acceptance Scenarios**:

1. **Given** a `T-` row `done` whose issue has no merged pull request (none, only open ones, or
   one merged into another base), **When** the bot computes the tickets, **Then** the ticket is
   Done, resolution Done, reason "roadmap row done".
2. **Given** a `T-` row `done` without an issue, **When** the bot computes it, **Then** it is Done.

---

### User Story 3 - An Epic waits for its items (Priority: P2)

On a minor release the release-prep commit sets the epic's row `done` on `develop`; the Epic's
ticket waits until none of its items waits for deployment.

**Why this priority**: otherwise the Epic shows Done before its items are live.

**Independent Test**: compute an `E` row `done` with one item in Ready for Deployment, then with
all items Done.

**Acceptance Scenarios**:

1. **Given** an `E` row `done` and one of its items in Ready for Deployment, **When** the bot
   computes the tickets, **Then** the Epic is Ready for Deployment.
2. **Given** an `E` row `done` and no item in Ready for Deployment (all Done, Won't Do, or no
   items), **When** the bot computes the tickets, **Then** the Epic is Done, reason "roadmap row
   done".
3. **Given** an `E` row not `done` whose items are all Done, **When** the bot computes the
   tickets, **Then** the Epic is Done, reason "every item of the Epic done" (unchanged).

---

### User Story 4 - Tickets already Done stay Done (Priority: P2)

A ticket the bot set Done under the old rule is not moved back when the new rule computes Ready
for Deployment.

**Why this priority**: Done is monotonic (ADR-0081); a move back would be a correction against
the bot's own earlier write.

**Independent Test**: project a register holding a Task's ticket as Done while its computed state
is Ready for Deployment.

**Acceptance Scenarios**:

1. **Given** the register holds a Task's ticket as Done, **When** the computed state is Ready for
   Deployment, **Then** the ticket stays Done and no transition is made.

### Edge Cases

- Several merged pull requests on one issue: the last merged one decides (ADR-0081), also for a
  `T-` row.
- A `T-` row `done` whose issue is closed `not_planned` or `duplicate`: the row `done` wins as
  before for a row without a merged pull request; with one, the pull request decides (merged code
  wins, ADR-0082).
- A pull request merged into a base other than `develop` or `main`: it does not count.
- An `E` row `done` with an item in Ready for Deployment that the register already holds as Done:
  the Epic follows the computed states of its items; a registered Done Epic stays Done.
- A patch release after a hotfix (ADR-0085): the release Task's release-prep pull request stays on
  `develop`, so its ticket waits for the next release and gets that release's fixVersion.
- A `dropped` row is Won't Do whatever its pull requests (unchanged).
- An `E` row `done` with a `deferred` or `dropped` item and none in Ready for Deployment: the Epic
  is Done; only an item waiting for deployment holds it back.

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: The bot MUST compute the ticket of a `T-` row in state `done` whose issue has a
  merged pull request into `develop` or `main` by ADR-0081's "Done with code" (Ready for
  Deployment while the last such pull request is only on `develop`, Done with the fixVersion once
  it is an ancestor of `main`, Done before the first `v*` tag), whatever the issue's state.
- **FR-002**: The bot MUST keep a `T-` row in state `done` without such a pull request, or without
  an issue, Done without code (resolution Done, reason "roadmap row done").
- **FR-003**: Every merged pull request MUST count, whatever files it changes.
- **FR-004**: The bot MUST compute an Epic whose `E` row is `done` as Ready for Deployment while
  one of its items is computed Ready for Deployment, and as Done otherwise; an Epic whose items
  are all Done MUST stay Done.
- **FR-005**: A ticket the bot set Done MUST stay Done (unchanged from spec 429 FR-006).
- **FR-006**: The rules of Stories, Bugs, `dropped` rows, `not_planned` and `duplicate` issues and
  intake tickets MUST stay as they are.
- **FR-007**: `docs/runbooks/jira-overlay.md` and `docs/tech.md` MUST describe the rule, and the
  runbook MUST name the transitional difference for tickets set Done before the update.

### Key Entities

- **Ref**: a roadmap row or a Bug issue projected to one ticket (spec 429).
- **Computed state**: the state, resolution, reason and fixVersion the bot derives for a Ref.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: In a projection of core's repository as of 2026-12-10, T-56, T-57, T-59 and T-65
  compute Ready for Deployment instead of Done.
- **SC-002**: No `T-` row `done` with a merged pull request computes Done while that pull request
  is not on `main` (after the first tag), in the unit tests on the fake repository.
- **SC-003**: Every existing test of `tracker-sync` still passes, apart from the cases this spec
  changes, which are updated.

## Assumptions

- The pull requests of an issue are those ADR-0081 names (head `<type>/N-…` or a closing keyword
  with `#N`); the bot already reads them.
- Every product's Jira has the 10 states for every issue type (`bootstrap` requires them).
- The release Task's row is set `done` by `scripts/release.py prepare` in the release-prep pull
  request into `develop` (ADR-0076), which merges before the release merge into `main`.

## Sources *(mandatory)*

**Jira**: –

| Source | Reference | Used for |
|---|---|---|
| #491 | issue body, 2026-12-10 | scope and the maintainer's decisions |
| FR-49 | requirements register | the projection and its Done rule |
| ADR-0081 | accepted 2026-12-09 | the states, "Done with code", monotonic Done |
| ADR-0094 | proposed 2026-12-10 | the rule this spec implements |
| ADR-0074 | accepted | breaking-change check |
| ADR-0076 | accepted | the release Task's and the Epic's rows set `done` at release prep |
| ADR-0082 | accepted | merged code wins over a withdrawal |
| ADR-0085 | accepted | a patch release after a hotfix keeps its release-prep commit on `develop` |
| T-72 | docs/roadmap.md, E8 | the roadmap item |
