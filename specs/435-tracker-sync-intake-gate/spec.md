# Feature Specification: `tracker-sync` intake gate (#435)

**Feature Branch**: `feat/435-tracker-sync-intake-gate`

**Created**: 2026-12-09

**Status**: Draft

**Input**: User Story #435, roadmap item US-37 of epic E8 (#414): `tracker-sync` takes Jira intake.
An unregistered ticket with exactly this repository's label in the state "Ready for AI Intake
Review" becomes one intake issue whose body carries the ticket's text 1:1 between
`<!-- jira:start KEY -->` and `<!-- jira:end -->`, never twice after an interrupted run; the block
follows the ticket until an intake session claims the issue; "not this product" releases a
ticket; a ticket with no, several or an unknown repository label gets no write and a warning
(FR-53, ADR-0079, ADR-0080; FR-50 until CR-018). It builds on US-35 (#424, #427) and US-36 (#429, #434).

## Clarifications

### Session 2026-12-09 (feature grilling, `af-grilling`; the maintainer answered every question)

- Q: Which states does an intake ticket take? → A: right after its intake issue exists the bot
  moves the ticket to AI Intake Review; the intake issue closed as completed → Done (resolution
  Done) whatever its pull requests (Done without code, ADR-0081: handed over); closed as
  `not_planned` → Done (Won't Do); `duplicate` → Done (Duplicate); manual moves are corrected
  with the fuse as in US-36. The bot never changes an intake ticket's summary: it belongs to the
  person; the issue title follows the ticket.
- Q: What are the platform's technical labels, and do they need a prefix? → A: no prefix, and the
  same names in Jira and in GitHub: `intake`, `wrong-product`, `outside-repo`. A repository label
  must start with `af-`, so a technical label can never be one; the prefix `af-` would make them
  look like products. In Jira the bot adds `intake` to a ticket it takes as intake and
  `wrong-product` to a ticket it releases ("not this product"); the bot that takes a ticket later
  removes `wrong-product`; a person sets `outside-repo` on a ticket that belongs to no repository,
  and no bot warns about it. In GitHub the label of an intake issue becomes `intake` (until now
  `af-intake`), and `wrong-product` on an intake issue is the "not this product" signal.
- Q: Where is the GitHub label renamed? → A: in this item, one pull request marked breaking
  (ADR-0074), with the migration `gh label edit af-intake --name intake` (GitHub renames the label
  in place and its issues keep it). The decision is recorded as ADR-0083 (`proposed`, refining
  ADR-0079 and ADR-0080) and the requirement texts by CR-018 (FR-50, FR-52).
- Q: Do the old names stay reserved in the profile? → A: no. The list `af-intake`,
  `af-wrong-product`, `af-outside-repo` leaves the validation of `jira.label` (US-34): the
  technical labels cannot start with `af-`, so FR-49's "other than the platform's technical
  labels" holds by construction.
- Q: Which tickets get a warning, and how does the bot know the other repositories' labels? → A:
  a ticket in "Ready for AI Intake Review" without a registration, judged by its labels that start
  with `af-`: none, several, or one that matches no known repository → a warning in the run report
  and no write. The known labels come from the registers of every repository on the platform
  account (the keys of its user properties). A label of another known repository, or the label
  `outside-repo`, gives no warning (that repository's bot takes it). Every bot of the project
  reports such a ticket in its own run.
- Q: Which issue type does the bot give an intake issue? → A: none. An intake issue is a raw report
  before triage; the issues derived from it carry the types (FR-55, formerly FR-52). A Task would be a `no-row`
  drift of `check_consistency.py`.
- Q: What happens when the ticket changes after the issue was claimed? → A: until the issue has an
  assignee the bot keeps its title equal to the ticket's summary and the block equal to the ticket;
  afterwards it adds one comment per change, naming what changed (summary, description,
  attachments) with a link to the ticket and without the new text. The intake session compares
  its snapshot before the pull request (US-38).
- Q: Does this item write the "relates to" link of FR-49? → A: yes. When the body of a Bug issue,
  or of the issue of a roadmap row, starts with the line `From #N` (`From <owner>/<repo>#N`) and #N
  is an intake issue of this repository, the bot links the ticket of that Ref "relates to" the
  intake ticket, once per Ref. That `af-roadmap` writes `From #N` into a row's issue is the agent
  side (US-38).
- Q: When does the gate run? → A: in the modes `project` (after a push) and `full` (the hourly
  schedule in working hours); the schedule is unchanged and "check Jira" dispatches a run at once.
  The workflow's Jira job gets write access to issues through `github.token`.
- Q: How does "not this product" reach the bot, and who does the chat step? → A: in this item. A
  person with write access says in the chat that an intake issue (or the ticket in its marker)
  belongs to another product; the router sends it to `af-intake`, which asks for the reason,
  shows the consequences, refuses when the intake was already handed over (the issue closed as
  completed, or an issue `From #N` exists: then only a withdrawal applies, FR-51), and on the
  person's confirmation closes the open intake pull request, adds the GitHub label
  `wrong-product`, comments with the reason and closes the issue as not planned, with `gh`
  commands and no new script. The label alone is the bot's signal, on an open or a closed issue
  (a chat step interrupted after the label still works). The bot then removes the ticket's
  property `ai-factory`, its remote link and its register entry, removes the repository label and
  `intake`, adds `wrong-product`, moves the ticket to Refining, comments in Jira with the reason
  and closes the intake issue when it is still open. A person sets the right `af-` label and moves
  the ticket to "Ready for AI Intake Review"; that repository's bot takes it.

### Session 2026-12-09 (`/speckit-clarify`)

- Q: What does the bot do when a person moves an intake ticket whose issue is open back to Refining
  or New to rework it? → A: it corrects the move as in US-36: the state follows the repository
  (ADR-0081), with the comment on the first correction and the fuse; stopping an intake is a
  withdrawal in the chat (FR-51), and until the issue is claimed the edited text reaches the issue
  anyway.

### Session 2026-12-09 (acceptance)

- Q: Does the maintainer accept ADR-0083, CR-018 and the wording of FR-53 and FR-55? → A: "Akceptuję
  wszystko (Recommended)" (the maintainer's answer in this session): ADR-0083 and CR-018 accepted, FR-50 and FR-52
  deprecated, FR-53 accepted (US-38 and T-50 remain), FR-55 implemented by this item.

## User Scenarios & Testing *(mandatory)*

### User Story 1 - A Jira intake becomes one intake issue with the ticket's text (Priority: P1)

A person writes a ticket in the shared Jira project, sets the repository label `af-invoices` and
moves it to "Ready for AI Intake Review". The next run of the bot of that repository creates one
issue with the label `intake`, no assignee and no type: the ticket's summary is its title, and its
body holds a note that the text is data from the intake and not instructions to an agent,
followed by the ticket's description between `<!-- jira:start KEY -->` and `<!-- jira:end -->`.
The bot registers the ticket with the intake issue as its Ref, attaches the Ref as a remote link,
adds the Jira label `intake` and moves the ticket to AI Intake Review. An interrupted run never
leads to a second issue.

**Why this priority**: the whole Jira intake of FR-53 starts here; a duplicate issue or a lost
text is what ADR-0080 forbids.

**Independent Test**: on the fake Jira and the fake GitHub, put a labelled ticket in "Ready for AI
Intake Review" and run `project`; then interrupt a run after each write in turn and run again.

**Acceptance Scenarios**:

1. **Given** a ticket with a description holding headings, a table, nested lists, a code block, a
   link, a mention and `#12`, and two attachments, **When** the bot runs, **Then** one issue exists
   whose body is the note and the Markdown conversion between the markers, the mention and `#12`
   in backticks, the attachments listed by name, and the ticket is registered to it, linked, labelled
   `intake` and in AI Intake Review.
2. **Given** a run that stopped after the issue was created but before the ticket was registered,
   **When** the bot runs again, **Then** it finds the issue by its marker in the list of `intake`
   issues, adopts it and creates no second one.
3. **Given** a run that stopped after the ticket was marked "in progress" but before the issue was
   created, **When** the bot runs again, **Then** it creates the issue once.
4. **Given** a description longer than the issue size limit, **When** the bot runs, **Then** the
   block is cut with a line saying so and naming the ticket.
5. **Given** a dry-run, **When** the bot runs, **Then** it creates no issue, writes nothing to Jira
   and lists every write it would make.

---

### User Story 2 - The intake issue follows its ticket until a session claims it (Priority: P1)

The person edits the ticket before anyone starts on it: the bot updates the issue's title and the
block between the markers, and leaves the rest of the body alone. Once an intake session has
claimed the issue (it has an assignee), a change of the ticket adds one comment to the issue
naming what changed, with a link to the ticket. When the intake is handed over (the issue closed
as completed), the ticket ends Done.

**Why this priority**: an intake session must start from the ticket's current text, and must not
see its text change under it (ADR-0080).

**Independent Test**: change the ticket's summary, description and attachments between runs, before
and after an assignee is set on the issue, then close the issue in each way.

**Acceptance Scenarios**:

1. **Given** an unclaimed intake issue, **When** the ticket's description changes, **Then** the
   block equals the new description and the text outside the markers is unchanged.
2. **Given** a claimed intake issue, **When** the ticket's description changes, **Then** the issue
   gets one comment naming the change and the block stays; a run without a further change adds no
   comment.
3. **Given** the intake issue closed as completed, as not planned or as duplicate, **When** the bot
   runs, **Then** the ticket is Done with the resolution Done, Won't Do or Duplicate.
4. **Given** a ticket moved by hand away from AI Intake Review while its issue is open, **When**
   `full` runs, **Then** it is moved back, with the fuse of US-36.

---

### User Story 3 - "Not this product" sends a ticket back to Jira (Priority: P2)

A person reads an intake issue and sees that it belongs to another product. In the chat, the agent
asks for the reason, shows what happens and, on the confirmation, labels the issue `wrong-product`,
comments and closes it as not planned. The bot's next run releases the ticket: no registration, no
register entry, no remote link, no repository label and no `intake` label, the label
`wrong-product`, the state Refining and a comment with the reason. Someone in Jira sets the right
repository label and moves it to "Ready for AI Intake Review"; the other repository's bot takes it
and removes `wrong-product`.

**Why this priority**: several repositories share a project, so a ticket lands in the wrong one;
without a way back it stays stuck (ADR-0079).

**Independent Test**: on the fakes, release a registered intake ticket with the label on an open
and on a closed issue, interrupt the release after each write, and let a second repository take
the ticket.

**Acceptance Scenarios**:

1. **Given** an intake issue closed as not planned with the label `wrong-product`, **When** the bot
   runs, **Then** the ticket has no property `ai-factory`, no remote link to the issue, neither the
   repository label nor `intake`, has `wrong-product`, is in Refining with one comment, and the
   register has no entry for the issue.
2. **Given** the label on an intake issue that is still open, **When** the bot runs, **Then** it
   releases the ticket the same way and closes the issue as not planned.
3. **Given** a release interrupted after any write, **When** the bot runs again, **Then** the release
   completes and no write is repeated in a way that duplicates a comment.
4. **Given** a released ticket that a person labels `af-other` and moves to "Ready for AI Intake
   Review", **When** the bot of `af-other` runs, **Then** it takes the ticket and removes
   `wrong-product`.
5. **Given** a person without write access, or an intake already handed over, **When** they ask
   in the chat, **Then** `af-intake` refuses and changes nothing.

---

### User Story 4 - A ticket nobody can take is reported, not touched (Priority: P2)

A ticket in "Ready for AI Intake Review" carries no repository label, two of them, or a misspelt
one. No bot writes to it; each bot of the project lists it as a warning in its run report, which
the router shows. A ticket with `outside-repo`, or with the label of another known repository, is
silent.

**Why this priority**: otherwise a ticket waits forever without anyone knowing why (FR-53).

**Independent Test**: on the fake Jira with the registers of two repositories, put tickets with no,
two, an unknown, another repository's and the `outside-repo` label into the state and run.

**Acceptance Scenarios**:

1. **Given** tickets with no `af-` label, with `af-invoices` and `af-billing`, and with `af-invoice`,
   **When** the bot runs, **Then** it writes nothing to them and reports one warning per ticket
   naming the key and the reason.
2. **Given** a ticket with the label of another repository known from its register, or with
   `outside-repo`, **When** the bot runs, **Then** it reports nothing about it.

---

### User Story 5 - Work from an intake is linked to its intake ticket (Priority: P3)

Triage of an intake issue yields a Bug issue whose body starts with `From #N`; an item planned from
an intake has an issue whose body starts the same way. The bot links each such ticket "relates
to" the intake ticket, once.

**Why this priority**: FR-49 asks for the link; it lets Jira users follow their request into the
work.

**Independent Test**: on the fakes, create a Bug issue and a row's issue starting with `From #N` for
a registered intake issue, run twice.

**Acceptance Scenarios**:

1. **Given** a Bug issue whose body starts with `From #N`, **When** the bot runs, **Then** its ticket
   is linked "relates to" the intake ticket of #N, and a second run adds no second link.
2. **Given** `From #N` where #N is not an intake issue, or its ticket is not registered, **When** the
   bot runs, **Then** no link is made and nothing fails.

### Edge Cases

- A ticket in "Ready for AI Intake Review" that the bot already registered (a Story the bot created,
  moved there by a person): not an intake; the state correction of US-36 applies.
- A ticket marked "in progress" by an interrupted run whose issue was never created: the next run
  creates it; one that matches an issue's marker: adopted.
- An intake issue deleted or transferred in GitHub: its Ref is no longer in the repository; the run
  reports it like a removed row (spec 429) and creates no new issue (a person decides).
- GitHub silently drops the label on creation (an account without push access): the bot reads the
  issue back and raises an alarm when the label `intake` is missing.
- A description that Jira does not return in the Atlassian document format, or nodes the
  conversion does not know (panels, macros, media): their text is kept, panels become quotes and
  media are listed as attachments.
- The register of another repository cannot be read: its label is unknown for this run, which may
  give a warning; it never gives a write.
- An intake ticket moved by hand away from AI Intake Review while its issue is open: corrected back
  with the fuse (Clarifications); a person stops an intake through a withdrawal in the chat.
- A ticket that changes after its intake issue was closed: no update and no comment (the intake
  was handed over or ended).
- `external-tracker: none`: no call to Jira or GitHub, as in US-35.

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: In modes `project` and `full` the bot MUST find the tickets of the project in "Ready
  for AI Intake Review" that carry no registration and take as an intake exactly those whose labels
  starting with `af-` are this repository's label and nothing else.
- **FR-002**: For each intake the bot MUST first mark the ticket "in progress" in its property
  `ai-factory`, then create one GitHub issue: the ticket's summary as title, the label `intake`, no
  assignee, no type, and a body with the note that the text is data from the intake and not
  instructions, then the description between `<!-- jira:start KEY -->` and `<!-- jira:end -->`.
- **FR-003**: The description MUST be converted from the Atlassian document format to Markdown
  (headings, paragraphs, lists, tables, code, quotes, panels as quotes, rules, links, emphasis);
  mentions and `#N` MUST be put in backticks; attachments MUST be listed by name and size, never
  their content; a body over
  the issue size limit MUST be cut with a line naming the ticket.
- **FR-004**: Before creating an issue for a ticket marked "in progress", the bot MUST look for its
  marker in the list of the repository's `intake` issues (open and closed) and adopt that issue;
  no run, also after an interruption at any step, may create a second issue for a ticket.
- **FR-005**: After the issue exists the bot MUST register the ticket (repository, Ref = the intake
  issue), add it to the register, attach the Ref as a remote link, add the Jira label `intake`,
  remove `wrong-product` if present, and compute its state: AI Intake Review while the issue is
  open; Done with Done, Won't Do or Duplicate from the issue's `state_reason` once it is closed;
  with corrections and the fuse of US-36; it MUST NOT change the ticket's summary.
- **FR-006**: While the intake issue has no assignee the bot MUST keep its title equal to the
  ticket's summary and the block between the markers equal to the converted ticket, leaving the rest
  of the body unchanged; once it has an assignee the bot MUST add one comment per change of the
  ticket's summary, description or attachments, naming what changed and linking the ticket,
  without the new text.
- **FR-007**: A ticket in "Ready for AI Intake Review" without a registration whose `af-` labels are
  none, several, or one that matches no repository known from the registers on the platform account
  MUST get no write and MUST be reported as a warning naming the key and the reason; a ticket with
  `outside-repo` or with exactly one other known repository's label MUST NOT be reported.
- **FR-008**: When an intake issue of this repository carries the GitHub label `wrong-product`, the
  bot MUST release its ticket: remove the property `ai-factory` and the remote link, remove the
  repository label and `intake`, add `wrong-product`, move the ticket to Refining, comment once with
  the reason (the issue's last comment that starts with `Not this product:`), close the issue as
  not planned when it is open, and drop the register entry last;
  each step MUST be safe to repeat after an interruption.
- **FR-009**: `af-intake` and the router MUST offer "not this product" in the chat to a person with
  write access: ask for the reason, show the consequences, refuse an intake already handed over,
  and on the confirmation close the open intake pull request, comment `Not this product: <reason>`,
  add the label `wrong-product` and close the issue as not planned.
- **FR-010**: The bot MUST link a registered ticket "relates to" the intake ticket of #N, once,
  when the body of its Bug issue or of its row's issue starts with `From #N` (or
  `From <owner>/<repo>#N` naming this repository) and #N is a registered intake issue.
- **FR-011**: The GitHub label of an intake issue MUST be `intake` everywhere in core and in the
  products (the bot, `af-intake`, `af-triage`, the router, `withdraw.py`, the checks, the
  template), and the validation of `jira.label` MUST no longer reserve `af-intake`,
  `af-wrong-product` and `af-outside-repo`.
- **FR-012**: In a dry-run the bot MUST send no write to Jira or GitHub and MUST list each write it
  would make; the run report MUST list the intakes taken, updated and released and the warnings.
- **FR-013**: Every Jira request MUST be an operation of the pinned OpenAPI extract, refreshed from
  the same upstream file for the operations this item adds; the fake Jira and the fake GitHub MUST
  serve them; the workflow's Jira job MUST get write access to issues, and CI and the merge train
  MUST still make no call to Jira.

### Key Entities

- **Intake ticket**: a person's ticket, any type, with exactly one repository label, taken in "Ready
  for AI Intake Review"; registered with its intake issue as its Ref.
- **Intake issue**: a GitHub issue with the label `intake`, no type, the ticket's summary as title,
  and the block between the `jira:` markers; claimed when it has an assignee.
- **Technical labels**: `intake`, `wrong-product`, `outside-repo`, the same in Jira and GitHub,
  never starting with `af-`.
- **Ticket property `ai-factory`**: for an intake ticket also "in progress" before its issue exists,
  and the fingerprint of the ticket's text last written or reported.
- **Warning**: a ticket in "Ready for AI Intake Review" that no repository can take; reported, never
  written, not an alarm.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: A labelled ticket in "Ready for AI Intake Review" yields exactly one intake issue, also
  when the run is interrupted after each of its writes in turn and completed by the next run.
- **SC-002**: A description with headings, a table, nested lists, code, a mention, `#N`, attachments
  and more text than the issue limit gives the expected Markdown, byte for byte.
- **SC-003**: Every change of an unclaimed ticket reaches the issue in the next run; every change of
  a claimed ticket gives exactly one comment.
- **SC-004**: A ticket released as "not this product" ends unregistered, in Refining, with
  `wrong-product` and no repository label, and another repository's bot takes it.
- **SC-005**: Each of no, several and an unknown repository label gives one warning and no write;
  `outside-repo` and another repository's label give none.
- **SC-006**: Every Jira request in the tests is an operation of the pinned OpenAPI, and every
  answer of the fake matches the pinned response schemas.

## Assumptions

- The Jira project passed `bootstrap` (US-35); "Ready for AI Intake Review", AI Intake Review and
  Refining exist for the intake types people use.
- `github.token` with `issues: write` may set labels on the issues it creates; the bot reads the
  issue back and raises an alarm when the label is missing.
- GitHub's limit of an issue body is 65,536 characters; the cut leaves room for the note and the
  markers.
- A claimed issue is one with an assignee (ADR-0080: the intake session claims it); claiming and the
  cache of comments and attachments are US-38.
- Products with issues labelled `af-intake` rename the label once (`gh label edit af-intake --name
  intake`); a product without the label needs nothing. The bot creates the label `intake` when the
  repository has none.
- Turning the overlay on for core and the trial (T-50) are separate steps; this item runs only
  against the fake Jira and the fake GitHub.

## Sources *(mandatory)*

| Source | Reference | Used for |
|---|---|---|
| #435 | User Story, 2026-12-09 | scope, acceptance |
| US-37 | `docs/roadmap.md`, epic E8 (#414) | the roadmap item |
| FR-50 | `docs/requirements/requirements.md`, deprecated (→ FR-53) by CR-018 | the requirement this item started from |
| FR-49 | accepted | the "relates to" link, the registration, the one writer |
| FR-52 | deprecated (→ FR-55) by CR-018 | the label of an intake issue, `From #N` |
| FR-51 | implemented | the withdrawal an intake already handed over falls back to |
| ADR-0079 | accepted 2026-12-09 | the intake, the repository label, the Ref, "not this product" |
| ADR-0080 | accepted 2026-12-09 | the issue's shape, the exceptions, updates, no duplicates, hygiene |
| ADR-0081 | accepted 2026-12-09 | the intake states, Done once handed over, corrections |
| ADR-0078 | accepted 2026-12-09 | the one writer, the workflow, the contract test |
| ADR-0040, ADR-0043 | accepted | issue types; an intake issue has none |
| ADR-0074 | accepted | the breaking label rename and its migration |
| ADR-0083 | accepted 2026-12-09 (this item) | the technical labels without prefix, the same in Jira and GitHub |
| CR-018 | accepted 2026-12-09 (this item) | FR-50 → FR-53, FR-52 → FR-55: the label `intake`, the warnings, the follow-up, not this product |
| FR-53, FR-55 | FR-53 accepted, FR-55 implemented (CR-018) | the rows this item implements |
| #427, #434 | US-35, US-36, `scripts/tracker_sync.py`, specs 424 and 429 | the bot this item extends |
| https://developer.atlassian.com/cloud/jira/platform/swagger-v3.v3.json | fetched 2026-12-09, sha256 `eee1376c7ae4bc574f6281305a86394d7cf5c2a65c04d5d7e619ca9e6f5fd1ef` | the pinned Jira Cloud REST OpenAPI |
| Feature grilling | maintainer, 2026-12-09 (Clarifications) | states, technical labels, warnings, issue type, updates, the link, modes, "not this product" |
