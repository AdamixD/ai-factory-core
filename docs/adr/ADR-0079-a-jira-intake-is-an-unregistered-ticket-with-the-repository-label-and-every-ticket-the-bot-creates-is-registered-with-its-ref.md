---
status: accepted
date: 2026-12-09
decision-date: 2026-12-09
deciders: Adam Dąbkowski
supersedes:
superseded-by:
refines: ADR-0034
---
# ADR-0079 A Jira intake is an unregistered ticket with the repository label, and every ticket the bot creates is registered with its Ref

## Context and Problem Statement
The bot of ADR-0078 must know which ticket is an intake to process, which ticket mirrors work in
the repository, and which repository a ticket belongs to. A typical Jira project offers only the
issue types Task, Story, Bug, Epic, Initiative, Theme and Test, and without administrator rights
no issue type, field or project property can be added. Several repositories may share one Jira
project. Today `af-triage` changes the type of an issue that already is the report
(ADR-0034, `skills/af-triage/SKILL.md` step 5).

How does the bot recognise an intake, record which tickets are its own, and keep the Jira type
Bug meaning a confirmed defect?

## Decision Drivers
- no duplicate tickets or issues, also after an interrupted run
- the bot must not depend on an issue type whose workflow it cannot read without an administrator
- the Jira type Bug means a confirmed defect
- a short, readable repository label, unique in the project

## Considered Options
1. An intake is any unregistered ticket with the repository label; Initiative is the recommended
   type; every intake yields new tickets
2. An intake is only a ticket of type Initiative; a ticket of another type goes back to Refining
3. People create a Bug or an Initiative; a Bug is handled directly

## Decision Outcome
Chosen option: "1", because it depends on no issue type or its workflow, keeps one way of
handling intake, and keeps the type Bug trustworthy.

- **Intake.** A ticket with the label `jira.label` in the state "Ready for AI Intake Review" that
  the bot has not registered yet, whatever its type. The recommended type for people is
  Initiative (Task as the fallback when Initiative lacks the states of ADR-0081). The bot never
  uses the Parent field.
- **New issues and tickets from every intake.** An intake issue never changes its type. The bot
  creates an Epic for an `E` row, a Story for a `US-` row, a Task for a `T-` row and a Bug for a
  Bug issue, each linked "relates to" the intake ticket. `af-triage`, for an issue with the label
  `af-intake`, creates a new Bug issue and closes the intake issue instead of changing its type;
  this refines ADR-0034.
- **Repository label.** The exact value of `jira.label`: lower-case letters, digits and hyphens,
  prefix `af-`, no colon (colons in labels have known JQL problems); the platform's technical
  labels (`af-intake`, `af-wrong-product`, `af-outside-repo`) are not allowed. The bot checks at
  every run that no ticket with the label belongs to another repository. The label of a
  registered ticket belongs to the bot: it restores a removed or changed label and comments once;
  when the configured label changes, the bot replaces it on its own tickets. Exactly one matching
  repository label → the ticket is taken; none, several or a misspelt one → no bot writes, and
  the router warns.
- **Ref.** The object in GitHub that a ticket mirrors (`<repo>#41` for an issue, `<repo>/US-14`
  for a roadmap row), shown as a remote link in the ticket with a `globalId`, so writing it again
  never duplicates it; set once. An intake ticket's Ref is its intake issue.
- **Registration.** The ticket property `ai-factory` (repository, Ref, correction counter) is
  written in the same call that creates the ticket, so no ticket of the bot is ever unregistered.
  The mapping register is a property of the platform account, one key per repository. JQL by
  label is only a filter.
- **Wrong product.** In the chat ("not this product"), the old repository's bot removes the
  registration, the register entry and the link, and moves the ticket to Refining; the new
  repository's bot takes it after its label changes.
- A spec cites its ticket in a field `**Jira**` of `spec.md` only; the intake's materials go to
  `docs/sources/` (ADR-0023).

### Consequences
- Good: works without an administrator and without knowing the types; no duplicates; one way of
  handling intake.
- Good: a "confirmed bugs" report is the filter on reporter = the platform account.
- Bad: a simple bug gives two tickets (the intake and the Bug); the intake closes right after
  triage.
- Bad: one core skill changes (`af-triage`).

### Confirmation
- The bot's contract tests: a run interrupted at any step creates no duplicate (US-36, US-37).
- An `af-triage` eval: an `af-intake` issue classified as a defect yields a new Bug issue and a
  closed intake issue with its type unchanged (US-39).
- On the trial project, a Bug created by a person goes through intake and triage (T-50).

## Pros and Cons of the Options

### 1. Unregistered ticket
- Good: independent of types and workflows; nobody is stuck with "the wrong type".
- Bad: the intake type is only a recommendation.

### 2. Initiative only
- Good: the type itself marks an intake.
- Bad: Initiative above Epic may have no states and not be on the board; the bot must know the
  type's name.

### 3. Bug or Initiative
- Good: a simple bug is one ticket.
- Bad: three ways of handling a Bug, an untrustworthy type Bug, and a conflict with "only the bot
  sets Done" when a ticket is misclassified.

## More Information
- Refines ADR-0034 (triage of an intake issue yields a new Bug issue).
- Related: FR-49, FR-50 (CR-015), ADR-0023, ADR-0040, ADR-0078, ADR-0080, ADR-0081; roadmap E8
  (US-36, US-37, US-39).
- Migrated from vault:ADR-0033 (accepted in the vault on 2026-12-09).
