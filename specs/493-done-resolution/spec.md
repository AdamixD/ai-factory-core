# Feature Specification: tracker-sync resolves the tickets it moves to Done, and bootstrap names the gap (#493)

**Feature Branch**: `fix/493-done-resolution`

**Created**: 2026-12-10

**Status**: Draft

**Input**: Bug #493 (from intake issue #492, Jira AF-155): after the first projection on core (run 48529655274,
2026-12-10), all 115 tickets of project `AF` in Done have no resolution, so Jira counts them as unresolved. `AF`'s
transitions to Done take no fields; the bot writes the comment fallback only for a resolution other than Done
(`scripts/tracker_sync.py:1785`), and `bootstrap` checks only that the resolutions exist (`:642`). Defect of FR-49
(spec 429 FR-007 and US2/2, spec 424, ADR-0081 "Resolutions").

## Clarifications

### Session 2026-12-10 (grilling; the maintainer answered every question)

- Q: Is this a defect or a requirements change? → A: Defect: FR-49 and spec 429 US2/2 require "Done with the
  resolution Done", FR-007 of spec 429 a comment when the transition takes no resolution, and FR-49 that `bootstrap`
  reports the resolutions and stops on any gap; the bot leaves Done tickets unresolved without a comment, and
  `bootstrap` reports no gap.
- Q: fix or hotfix? → A: fix, into `develop`: the overlay reaches `main` with v0.4.0.
- Q: How does `bootstrap` detect it without administrator rights? → A: Screen or evidence. For each type the bot
  creates (Epic, Story, Task, Bug) it reads the transition to Done of one ticket outside Done. The field Resolution on
  it passes. Without the field it passes only when a ticket of that type in Done has a resolution (the evidence of a
  post-function); otherwise a gap names the fix in Jira. A ticket with the repository label in Done without a
  resolution is a gap too. With no ticket to read, the type is "not checked" and the projection catches it.
- Q: What does the projection do when a ticket ends in Done without a resolution? → A: It reads the ticket back after
  the move. No resolution: a comment with the computed resolution and its reason (Done too) and an alarm for the
  ticket. A resolution other than the computed one (a post-function set Done, the computed one is Won't Do): the
  comment only, as before.
- Q: What happens to the 115 tickets already in Done in `AF`? → A: A runbook step the maintainer does in Jira after
  fixing the workflow (a bulk change by JQL; Won't Do and Duplicate apart). `bootstrap`'s gap shows whether any are
  left. No bot mode.

## User Scenarios & Testing *(mandatory)*

### User Story 1 - bootstrap stops before the first write when Done cannot be resolved (Priority: P1)

A maintainer turns the overlay on for a project whose transitions to Done take no resolution and whose workflow sets
none.

**Why this priority**: the gap must be found before the bot writes, not after a hundred tickets.

**Independent Test**: the fake Jira with tickets of every type, no field Resolution on the transitions and no
post-function.

**Acceptance Scenarios**:

1. **Given** a project whose transition to Done offers no Resolution and whose Done tickets have none, **When**
   `bootstrap` runs, **Then** it reports a gap per type that names the fix in Jira (the field Resolution on the
   transition's screen, or a post-function that sets it) and exits 1.
2. **Given** the field Resolution on the transition to Done, **When** `bootstrap` runs, **Then** the check passes.
3. **Given** no field but a resolved ticket of that type in Done, **When** `bootstrap` runs, **Then** the check passes
   and names the workflow as what sets the resolution.
4. **Given** a ticket with the repository label in Done without a resolution, **When** `bootstrap` runs, **Then** it
   reports a gap that names a ticket and the runbook's correction.
5. **Given** no ticket of a type outside Done, **When** `bootstrap` runs, **Then** that type is "not checked" and is
   no gap.

### User Story 2 - every ticket the bot moves to Done is resolved or explained (Priority: P1)

A maintainer reads a ticket the bot moved to Done.

**Why this priority**: an unresolved Done ticket counts as open in every Jira report.

**Independent Test**: the fake Jira with no field Resolution on the transitions, with and without a post-function.

**Acceptance Scenarios**:

1. **Given** the field on the transition to Done, **When** the bot moves a ticket there, **Then** the ticket has the
   computed resolution and no comment.
2. **Given** no field and no post-function, **When** the bot moves a ticket to Done as completed, **Then** the ticket
   gets the comment "Resolution: Done (…)" and the run raises an alarm for it.
3. **Given** no field and a post-function that sets Done, **When** the bot moves a ticket there as not planned,
   **Then** the ticket gets the comment "Resolution: Won't Do (…)" and no alarm; as completed, neither.

### Edge Cases

- A sample ticket with no direct transition to Done (a stricter workflow): the type is "not checked".
- A Jira that answers 401 to the reads of the check: the gap names the missing scope, as for every check.
- A dry-run moves nothing, so it reads nothing back and raises no such alarm.

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: `bootstrap` MUST check, per type the bot creates, that a move to Done can be resolved: the field
  Resolution on the transition to Done of a ticket outside Done, or a resolved ticket of that type in Done. Neither
  MUST be a gap naming the fix in Jira; no ticket to read MUST be "not checked".
- **FR-002**: `bootstrap` MUST report a gap when a ticket with the repository label is in Done without a resolution,
  naming one ticket and the runbook's correction.
- **FR-003**: After a move to Done without setting the field, the bot MUST read the ticket back. Without a resolution
  it MUST comment the computed resolution and its reason, Done included, and raise an alarm for the ticket; with a
  resolution other than the computed one it MUST comment only.
- **FR-004**: The checks MUST only read: `bootstrap` still writes nothing but its invalid probe.
- **FR-005**: Tests MUST use `scripts/tests/fake_jira.py` and make no call to a real Jira.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: The regression tests (`test_tracker_sync.py` `DoneResolution`, `test_tracker_sync_projection.py`
  `DoneWithoutResolution`) fail on the code before the fix and pass after it.
- **SC-002**: On a project shaped like `AF` before the fix, `bootstrap` exits 1 before any projection.

## Assumptions

- Cause: `bootstrap` reads the resolutions only (`scripts/tracker_sync.py:642`), and `_move` comments only for a
  resolution other than Done and never reads the ticket back (`:1785`). The fake Jira defaults to a transition that
  offers the field and to a Done that sets the resolution, so no test saw `AF`'s shape.
- Without administrator rights the bot cannot read a workflow or its post-functions (ADR-0078): a sample ticket is the
  only way to see a transition's fields.
- Out of scope: correcting the tickets already in Done (a runbook step in Jira, see Clarifications), and any change of
  the managed workflow or the generator.

## Sources *(mandatory)*

**Jira**: AF-155

| Source | Reference | Used for |
|---|---|---|
| #493 | issue body, 2026-12-10 | steps, evidence, expected result |
| #492 | intake issue from AF-155 | the report |
| FR-49, ADR-0081 | `docs/requirements/requirements.md`, ADR-0081 "Resolutions" | the required behaviour |
| spec 429 | FR-007, US2/2 | the resolution and its comment fallback |
| spec 424 | bootstrap's checks | the gap rules |
| `docs/runbooks/jira-overlay.md` | "Result of the trial (2026-12-10)" | the finding and the 115 tickets |
