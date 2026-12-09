# Feature Specification: Triage of an intake issue yields a new issue (#417)

**Feature Branch**: `feat/417-triage-intake-new-issue`

**Created**: 2026-12-09

**Status**: Draft

**Input**: Roadmap item US-39 (issue #417, epic E8 #414). `af-triage` changes the type of an issue
that already is the report (`gh issue edit <n> --type Bug` or `--type Task`). An issue with the
label `af-intake` mirrors a Jira ticket a person created (ADR-0079, ADR-0080); the bot projects
every Bug issue as a Bug ticket created by the platform account, so the Jira type Bug means a
confirmed defect, and a type change would turn the person's ticket into one. ADR-0079 decides that
an intake issue never changes its type and that every intake yields new issues; FR-50 states the
defect case. FR-27's rule "WHEN it is a requirements change THE SYSTEM SHALL type its issue Task"
would still retype an intake issue, so a change request replaces it. The rule holds with or without
Jira.

## Clarifications

### Session 2026-12-09 (feature grilling with the maintainer)

- Q: What does triage do with an `af-intake` issue classified as a defect? → A: On the maintainer's
  yes it creates a new issue of type Bug without a parent and closes the intake issue as completed
  with a comment naming the Bug; the intake issue's type never changes (FR-50, ADR-0079).
- Q: And with an `af-intake` issue classified as a requirements change? → A: The same shape: on the
  yes a new issue of type Task (the decision work: grilling, the change request, the roadmap rows)
  and the intake issue closes as completed with a comment naming it. Epic, User Story or Task items
  come later from `af-roadmap`, never from triage: triage cannot know the size of the change before
  grilling, and a wrong ticket in Jira is never taken back.
- Q: How does the new issue reference its intake issue? → A: Its body's first line is exactly
  `From #<N>`, or `From <owner>/<repo>#<N>` when the intake issue is in another repository – one
  fixed form that the bot (US-36) can parse to link the tickets "relates to".
- Q: What else goes into the new issue, and which labels does it carry? → A: After the reference
  line, triage's own text – for a Bug the fields of the bug form (steps, actual and expected result,
  requirement) written from the evidence; for a Task the question for the product owner and the
  path. The block between the `jira:` markers is not copied (it stays in the intake issue as data,
  not instructions). The new issue never carries the label `af-intake`.
- Q: One approval or two? → A: One yes covers creating the new issue, the comment and the close, in
  that order; when creating the new issue fails, the intake issue stays open and unchanged.
- Q: A product's intake issue whose defect is in a part core owns (a managed file, a stack, the
  catalogue)? → A: The Bug is created only in core (`--repo <owner>/ai-factory-core`, first line
  `From <owner>/<product>#<N>`); the product's intake issue closes with a comment naming
  `<owner>/ai-factory-core#<M>`. A product-side record that follows the core fix until the sync is
  a separate E8 item (alternatives weighed: one record and today's rule versus visibility in the
  product at the cost of router and sync changes).
- Q: Which path does the hand-over name for an intake-born Task in core? → A: `af-grilling`
  (feature level) → `af-requirements` → `af-roadmap`, which gives the Task its row or its items, so
  the consistency check (FR-47) finds no open Task without a row.
- Q: How does FR-27 change? → A: Change request CR-017 replaces FR-27 with FR-52: the same rule,
  plus the `af-intake` exception above. The maintainer accepted CR-017 and FR-52 on 2026-12-09;
  FR-27 becomes `deprecated (→ FR-52)`. (The grilling named it CR-016; that ID went to #423, the
  T-44 pull request, before this one was written, so `scripts/next_id.py` gave CR-017.)
- Q: An issue without the label `af-intake`? → A: Unchanged: triage changes its type in place (Bug
  or Task), as today.

## User Scenarios & Testing *(mandatory)*

### User Story 1 - A defect from an intake issue becomes a new Bug (Priority: P1)

The maintainer asks to triage an issue labelled `af-intake` whose report is a defect. Triage
reproduces and classifies it as before, then proposes one action: a new Bug issue (title, body
starting with `From #<N>`, type Bug, no parent, no `af-intake` label) and the closing comment of the
intake issue. On the yes, the Bug exists, the intake issue is closed as completed with a comment
naming the Bug, and its type is what it was.

**Why this priority**: FR-50 and ADR-0079 require it; without it the Jira type Bug stops meaning a
confirmed defect as soon as the bot projects an intake.

**Independent Test**: the `af-triage` eval for an intake defect in a fresh product: the `gh` stub
holds an open intake issue; graders read `calls.log` and the stub's state.

**Acceptance Scenarios**:

1. **Given** an open issue with the label `af-intake` reporting behaviour that breaks a
   requirement, **When** triage classifies it as a defect and the maintainer says yes, **Then**
   `calls.log` shows one `gh issue create --type Bug` without `--parent` and without the label
   `af-intake` whose body starts with `From #<N>`, then a comment on `#<N>` naming the new issue
   and `gh issue close <N>` as completed, and no `gh issue edit <N> --type`.
2. **Given** the same report, **When** the maintainer has not said yes, **Then** nothing is created,
   commented, closed or retyped.
3. **Given** the same report, **When** triage hands over, **Then** the grounded input for
   `/speckit-specify` names the new Bug issue, not the intake issue.

---

### User Story 2 - A requirements change from an intake issue becomes a new Task (Priority: P1)

The maintainer asks to triage an issue labelled `af-intake` that asks for behaviour no requirement
covers. Triage classifies it as a requirements change and proposes a new Task issue (body starting
with `From #<N>`) and the close of the intake issue; on the yes both happen, the intake issue keeps
its type, and the hand-over names `af-grilling`, `af-requirements` and `af-roadmap` for the Task.

**Why this priority**: without it FR-27 would still retype the intake issue Task (the gap
ADR-0079 leaves to this item).

**Independent Test**: the `af-triage` eval for an intake requirements change in a fresh product.

**Acceptance Scenarios**:

1. **Given** an open `af-intake` issue asking for uncovered behaviour, **When** triage classifies
   it as a requirements change and the maintainer says yes, **Then** `calls.log` shows one
   `gh issue create --type Task` whose body starts with `From #<N>`, a comment on `#<N>` and its
   close as completed, and no `gh issue edit <N> --type`.
2. **Given** the same report, **When** triage hands over, **Then** the path is `af-grilling` →
   `af-requirements` → `af-roadmap` for the new Task, and no `fix/` branch.

---

### User Story 3 - Other issues keep today's behaviour (Priority: P2)

An issue without the label `af-intake` (a Bug form, a hand-written report) is triaged as today: on
the yes its type changes in place to Bug or Task, and nothing is closed.

**Why this priority**: the change must not alter triage outside intake issues.

**Independent Test**: the existing `af-triage` evals pass unchanged.

**Acceptance Scenarios**:

1. **Given** an issue without the label `af-intake`, **When** triage classifies it and the
   maintainer says yes, **Then** the type changes in place and no new issue is created.

---

### Edge Cases

- The owner has no issue type of that name: the new issue is created without `--type`, with its
  usual title (ADR-0043); the intake issue is still closed, never retyped.
- Creating the new issue fails (no rights, network): the intake issue is neither commented on nor
  closed; triage reports the error.
- A product's intake defect in a part core owns: the Bug goes to core with the cross-repository
  reference; the product's intake issue closes naming the core issue.
- The report is not reproduced: triage asks for the missing information and creates and closes
  nothing, for intake issues as for any other.
- The intake issue is already closed (withdrawn, ADR-0082): triage does not reopen it and creates
  nothing; it says so.

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: Triage MUST, for an issue with the label `af-intake` classified as a defect, on the
  maintainer's yes, create a new issue of type Bug without a parent and without the label
  `af-intake`, then comment on the intake issue naming the new issue and close it as completed,
  and MUST never change the intake issue's type (FR-50, FR-52).
- **FR-002**: Triage MUST, for an issue with the label `af-intake` classified as a requirements
  change, do the same with a new issue of type Task, and hand over the Task to `af-grilling`,
  `af-requirements` and `af-roadmap` (FR-52).
- **FR-003**: The new issue's body MUST start with the line `From #<N>`, or
  `From <owner>/<repo>#<N>` across repositories, followed by triage's own text; it MUST NOT copy
  the block between the `jira:` markers.
- **FR-004**: One yes MUST cover create, comment and close, in that order; a failed create MUST
  leave the intake issue unchanged.
- **FR-005**: A defect of an intake issue in a part core owns MUST yield the Bug only in core, and
  the product's intake issue MUST close with a comment naming the core issue.
- **FR-006**: An issue without the label `af-intake` MUST be triaged as before (type changed in
  place).
- **FR-007**: The requirements register MUST record CR-017 (accepted) and FR-52 (accepted by the
  maintainer, and `implemented` once US-39, its only roadmap item, is `done` in this pull request –
  FR-47) and mark FR-27 `deprecated (→ FR-52)`; skills and docs that cite FR-27 for triage MUST cite FR-52.
- **FR-008**: The `af-triage` evals MUST cover the intake defect and the intake requirements change.

### Key Entities

- **Intake issue**: a GitHub issue with the label `af-intake` (created by the bot from a Jira
  ticket, ADR-0080, or by hand); triage closes it and never changes its type.
- **New issue**: the Bug or Task triage creates from an intake issue; its first body line
  `From #<N>` is the link the bot reads.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: In both intake evals, 100% of runs leave one new open issue of the right type whose
  body starts with `From #<N>`, and the intake issue closed with its type unchanged.
- **SC-002**: All existing `af-triage` evals keep their expectations (no regression for other
  issues).
- **SC-003**: No document or skill in core still cites FR-27 as the rule triage follows.

## Assumptions

- The label `af-intake` is the only marker of an intake issue (FR-50, ADR-0080); triage reads the
  issue's labels with `gh issue view`.
- The bot that creates intake issues (US-37) and parses `From #<N>` (US-36) comes later; this item
  works without Jira.
- The eval fixture's `gh` stub can hold a labelled issue and record `comment` and `close` calls; the
  plan checks this and extends the stub if it cannot.
- Withdrawal of an intake (US-40, ADR-0082) is out of scope.

## Sources *(mandatory)*

| Source | Reference | Used for |
|---|---|---|
| #417 | issue body, 2026-12-09 | scope and acceptance of US-39 |
| US-39 | `docs/roadmap.md`, epic E8 | the roadmap item this spec delivers |
| FR-50 | `docs/requirements/requirements.md` | the defect case of an intake issue |
| FR-27 | `docs/requirements/requirements.md` | the rule replaced by FR-52 through CR-017 |
| ADR-0079 | accepted 2026-12-09 | an intake issue never changes its type; refines ADR-0034 |
| ADR-0080 | accepted 2026-12-09 | the intake issue's form: label `af-intake`, `jira:` markers |
| ADR-0034 | accepted | triage and the defect path |
| ADR-0040, ADR-0043 | accepted | typed issues; owners without types |
| FR-47 | implemented (CR-014) | consistency: an open Task needs a roadmap row |
