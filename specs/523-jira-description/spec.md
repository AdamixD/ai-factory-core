# Feature Specification: Mirror the issue body into the Jira ticket description (#523)

**Feature Branch**: `feat/523-jira-description`

**Created**: 2026-12-10

**Status**: Draft

**Input**: User Story #523, roadmap item US-50 of epic E8 (#414): the description of every ticket
`tracker-sync` registers follows its issue's body 1:1, so a ticket says what the work is instead of only
linking to it; the bot owns the field without conflicts and never cuts it. Today the bot writes one
sentence and a link at creation and spec 429 FR-009 forbids any later change; with short titles (T-81)
the description is the only place in Jira where the scope can be read. ADR-0102 (proposed) reverses spec
429 FR-009; the requirement is FR-62 (CR-023), FR-49 stays as it is.

## Clarifications

### Session 2026-12-10 (feature grilling, `af-grilling`; the maintainer answered every question)

- Q: What is the description? → A: the issue's body 1:1, converted from GitHub Markdown to the Atlassian
  document format (headings, paragraphs, emphasis, inline code, code blocks, bullet, numbered and task
  lists, quotes, links, tables, rules; `#N` as a link to the GitHub issue), then a footer. A roadmap row
  without an issue: its Item and Notes. A Bug issue's ticket: the same rule as a row's issue. An intake
  ticket (FR-53) keeps the person's description; the bot never writes it.
- Q: Who owns the field? → A: the bot. A person's edit of the description in Jira becomes a comment on the
  ticket and the description is restored; nothing a person wrote is lost.
- Q: How long may an issue body be? → A: 30,000 characters, never cut. `af-roadmap` and `af-triage` keep
  the bodies they write within it and paraphrase instead of pasting. Over the limit the bot keeps the
  ticket's last description and warns in its report (which the router shows); `check_consistency.py`
  lists the issue. The issue templates and the docs name both limits (the title's 80 characters of T-81
  and the body's 30,000).
- Q: When is the description rewritten? → A: the register keeps a fingerprint of the description per Ref;
  the bot rewrites only when it changes. A `full` run backfills every registered ticket.
- Q: Amend FR-49 or a new FR? → A: a new FR (FR-62, CR-023); FR-49 unchanged.
- Q: In which runs is a person's edit detected? → A: every run (`project` and `full`); the search that
  lists the labelled tickets reads their descriptions too.
- Q: What happens at the backfill to a ticket whose current description is not the bot's old sentence
  ("Mirrored by tracker-sync from …")? → A: that text becomes a comment first, then the description is
  rewritten.
- Q: Where does `#N` point? → A: to the GitHub issue N of the repository.
- Q: A new trigger on `issues: edited` in the workflow? → A: no; the next `project` run (after a push) or
  the hourly `full` run carries a body change.
- Q: A fuse on restoring? → A: yes, as for states (ADR-0081): the third restore of one ticket's description
  within 7 days is not made; an alarm instead.
- Q: What is the footer? → A: a rule, then "Mirrored by tracker-sync from <Ref, a link> (<origin>). The
  repository owns this description, the summary, the state and the label (ADR-0078, ADR-0081, ADR-0102):
  change the work there; an edit here becomes a comment. Comments here are welcome."
- Q: A new ticket whose issue body is over the limit? → A: its description is "The issue body is over
  30,000 characters; read it on GitHub." and the footer; the report warns.

### Session 2026-12-10 (`/speckit-clarify`)

- Q: When the fuse has stopped restoring a ticket's description and the issue body then changes, does the
  bot write the new body? → A: yes; the fuse stops only the restore of an unchanged source. A changed body
  is always written, the person's text going into a comment first.

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Read the work in Jira (Priority: P1)

A person who follows the work in Jira (the product owner, a stakeholder) opens a ticket the bot mirrors
and reads what the work is – its summary, context, scope and acceptance – in the ticket's description,
formatted as it is on GitHub, without opening GitHub.

**Why this priority**: it is the story's value; with short titles the description is the only place in
Jira where the scope can be read.

**Independent Test**: run the bot (`full`) against the fake Jira with issues whose bodies use headings,
lists, task lists, code, links, tables and `#N`; every ticket's description is the converted body followed
by the footer.

**Acceptance Scenarios**:

1. **Given** a registered ticket whose description is the bot's old sentence, **When** a `full` run
   projects, **Then** its description is the issue body (converted) and the footer, and the register holds
   the description's fingerprint.
2. **Given** a ticket whose description already matches its issue body, **When** any run projects,
   **Then** the bot does not write the description.
3. **Given** an issue whose body was edited on GitHub, **When** the next `project` or `full` run projects,
   **Then** the ticket's description is the new body and the footer.
4. **Given** a roadmap row without an issue, **When** the bot projects it, **Then** its ticket's
   description is the row's Item and Notes and the footer.
5. **Given** a new roadmap row with an issue, **When** the bot creates its ticket, **Then** the ticket is
   created with the converted body and the footer as its description.

---

### User Story 2 - A person's edit in Jira is kept, not lost and not kept as the description (Priority: P1)

A person edits a mirrored ticket's description in Jira. The repository stays the one source of the
description: the person's text appears as a comment on the ticket, and the description returns to the
issue's body.

**Why this priority**: without it the field would have two owners and silently diverge, or a person's text
would be lost.

**Independent Test**: change a registered ticket's description in the fake Jira, run the bot; the ticket
has one new comment with the person's text and the description equals the issue body and footer again.

**Acceptance Scenarios**:

1. **Given** a ticket whose description a person changed since the bot last wrote it, **When** any run
   projects, **Then** a comment holds the person's text with one line saying why it moved, and the
   description is restored.
2. **Given** a ticket whose description the bot restored twice within 7 days, **When** a person edits it a
   third time, **Then** the bot does not restore it and raises an alarm naming the ticket.
3. **Given** a ticket the fuse stopped restoring, **When** its issue body changes, **Then** the bot moves
   the person's text into a comment and writes the new description.
4. **Given** a registered ticket at the backfill whose description is neither the bot's old sentence nor
   empty, **When** the `full` run backfills, **Then** that text becomes a comment before the description
   is rewritten.
5. **Given** an intake ticket (a person's ticket, FR-53), **When** any run projects, **Then** the bot reads
   and writes nothing of its description.

---

### User Story 3 - Long bodies stay whole (Priority: P2)

An agent writes an issue body; it stays within 30,000 characters by paraphrasing. When a body is over the
limit anyway, nothing is cut: the bot keeps the last description and warns, and the consistency check lists
the issue, so a person shortens the body.

**Why this priority**: it protects the description's 1:1 promise; it happens rarely.

**Independent Test**: give an issue a body of 30,001 characters; the bot does not write the description,
its report warns naming the issue and ticket, and `check_consistency.py` lists the issue.

**Acceptance Scenarios**:

1. **Given** an issue body over 30,000 characters and a ticket with a description, **When** any run
   projects, **Then** the description stays as it is and the report has a warning naming the issue, the
   ticket and the limit.
2. **Given** an issue body over the limit and no ticket yet, **When** the bot creates the ticket, **Then**
   its description is "The issue body is over 30,000 characters; read it on GitHub." and the footer, and
   the report warns.
3. **Given** an issue of a roadmap row or a Bug issue whose body is over the limit, **When**
   `check_consistency.py` runs, **Then** it lists that issue.
4. **Given** `af-roadmap` or `af-triage` writing an issue body, **When** the text would pass 30,000
   characters, **Then** the skill paraphrases instead of pasting; the issue templates name the limit.

### Edge Cases

- An empty issue body: the description is the footer alone.
- Markdown the Atlassian format cannot hold (HTML, images, footnotes, `<details>`): HTML comments are
  dropped, an image becomes a link to its URL, other HTML stays as plain text; the conversion never fails a
  run.
- A body that holds `#N` inside inline code or a code block: not a link.
- `owner/repo#N`: a link to that repository's issue N.
- An issue moves between rows or a row gains an issue: the description follows the row's current issue on
  the next run.
- A ticket the bot cannot write (refused, deleted): an alarm for that Ref, as for every other write; the run
  goes on.
- A dry run: the description writes and the comments are listed, not sent; the register is not written.
- A person's edit that only reorders or re-styles text: the comparison is on the content the bot reads back,
  so any change Jira stores counts as an edit.
- The description written is the same as what Jira already shows (for example after a run that wrote it but
  could not save the register): no write, the fingerprint is recorded.

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: The bot MUST give every ticket it registers (an `E`, `US-` or `T-` row, or a Bug issue) a
  description made of the issue's body converted from GitHub Markdown to the Atlassian document format,
  followed by the footer; a row without an issue gets its Item and Notes instead of a body.
- **FR-002**: The conversion MUST keep headings, paragraphs, emphasis, strikethrough, inline code, code
  blocks with their language, bullet, numbered and task lists (nested), quotes, links, tables and rules,
  MUST make `#N` and `owner/repo#N` outside code links to the GitHub issue, MUST drop HTML comments, and
  MUST never fail: what it cannot map stays as text, and a body it cannot convert at all becomes plain text with
  a warning in the run's report.
- **FR-003**: The footer MUST be a rule followed by "Mirrored by tracker-sync from <Ref, a link to the
  issue or the roadmap> (<origin>). The repository owns this description, the summary, the state and the
  label (ADR-0078, ADR-0081, ADR-0102): change the work there; an edit here becomes a comment. Comments here
  are welcome."
- **FR-004**: The bot MUST create a new ticket with its full description in the creating call.
- **FR-005**: The register MUST keep, per Ref, a fingerprint of the description the bot computed and a
  fingerprint of the description as Jira returned it after the bot's write; the bot MUST write the
  description only when the computed fingerprint changes or Jira's no longer matches.
- **FR-006**: Every run (`project` and `full`) MUST read the description of every labelled ticket in its
  search and treat a description that differs from the one the bot last wrote as a person's edit.
- **FR-007**: On a person's edit the bot MUST add one comment to the ticket with a line saying the
  repository owns the description and the person's text below it, then restore the description.
- **FR-008**: The bot MUST NOT make the third restore of one ticket's description within 7 days; it MUST
  raise an alarm naming the ticket and the Ref instead, as for state corrections (ADR-0081). The fuse
  stops only restores of an unchanged source: when the computed description changes, the bot writes it,
  the person's text going into a comment first.
- **FR-009**: Every run MUST backfill each registered ticket it examines that the register has no description
  fingerprint for, and a `full` run examines every registered ticket; a current description that is neither empty
  nor exactly the bot's old sentence (nothing typed into or around it) MUST become a comment first; one equal to
  the computed description is recorded without a write.
- **FR-010**: The bot MUST NOT cut a body: for a body over 30,000 characters (counted in the Markdown as
  GitHub holds it) it MUST keep the ticket's
  description as it is (a new ticket gets "The issue body is over 30,000 characters; read it on GitHub."
  and the footer) and add a warning to the report naming the issue, the ticket and the limit.
- **FR-011**: The bot MUST NOT read or write the description of an intake ticket (FR-53).
- **FR-012**: A dry run MUST list each description write and each comment instead of sending it.
- **FR-013**: `scripts/ci/check_consistency.py` MUST list every issue of a roadmap row and every Bug
  issue that is not an intake issue whose body is over 30,000 characters.
- **FR-014**: `af-roadmap` and `af-triage` MUST keep the issue bodies they write within 30,000 characters,
  paraphrasing source text instead of pasting it; the issue templates (`task`, `user-story`, `bug`, in core
  and in the product template) MUST name the title's 80 characters and the body's 30,000.
- **FR-015**: The docs (the Jira overlay runbook, `docs/tech.md`'s tracker section) MUST describe the
  description, the footer, the ownership, the comment on an edit, the fuse and the limit; ADR-0102
  (proposed) records the reversal of spec 429 FR-009, and FR-62 (CR-023) records the requirement.

### Key Entities

- **Description**: the ticket's field; its content is the converted issue body (or Item and Notes) and the
  footer.
- **Register entry** (per Ref): gains the computed description's fingerprint and the fingerprint of the
  description Jira returned after the write.
- **Ticket property** (per ticket): gains the times of the recent restores (for the fuse), next to the state
  corrections.
- **Restore comment**: a comment on the ticket holding a person's replaced description and the line that
  says why.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: After one `full` run every registered non-intake ticket's description equals its converted
  issue body (or Item and Notes) and the footer.
- **SC-002**: A run in which no body changed and nobody edited a description writes no description.
- **SC-003**: Every person's edit of a description is kept: 100% appear as a comment, and the description is
  restored in the same run, up to the fuse.
- **SC-004**: No description is ever shorter than its source because of a limit: a body over 30,000
  characters produces a warning and a listing, never a cut text.

## Assumptions

- Jira returns a description it stored in the Atlassian document format, possibly normalised (attributes
  added); the bot compares what Jira returns after its own write with what Jira returns later, never its own
  document with Jira's.
- Jira's description field holds the footer and a 30,000-character body converted (Jira's limit is 32,767
  characters of the stored text).
- The hourly `full` run and the `project` runs after pushes keep descriptions fresh enough; no new trigger.
- The router already shows the warnings and alarms of the latest run's report (FR-57); no router code
  changes.
- T-81 (titles of at most 80 characters) is separate work; this story only names that limit in the
  templates.

## Sources *(mandatory)*

**Jira**: –

| Source | Reference | Used for |
|---|---|---|
| #523 | User Story, 2026-12-10 | scope, decisions already made, acceptance |
| US-50 | `docs/roadmap.md`, epic E8 (#414) | the roadmap item |
| FR-49 | `docs/requirements/requirements.md`, accepted | the bot as the one writer, registration, the fuse's model |
| FR-53 | `docs/requirements/requirements.md`, accepted | intake tickets keep the person's text |
| FR-57 | `docs/requirements/requirements.md`, implemented | the router shows the report's warnings and alarms |
| ADR-0078 | accepted | the one writer, the workflow, the modes |
| ADR-0079 | accepted | the register and the Ref |
| ADR-0081 | accepted | owned fields, corrections and the fuse |
| ADR-0074 | accepted | the breaking-change self-assessment |
| spec 429 | `specs/429-tracker-sync-projection/spec.md`, FR-009 | the rule this story reverses (ADR-0102) |
| FR-62 | `docs/requirements/requirements.md`, proposed (CR-023) | the requirement this story implements |
| ADR-0102 | proposed 2026-12-10 | the decision: the bot owns the description, edits become comments, the limit |
| T-81 | #522 | the 80-character title limit named in the templates |
| Feature grilling | maintainer, 2026-12-10 (Clarifications) | every decision above |
