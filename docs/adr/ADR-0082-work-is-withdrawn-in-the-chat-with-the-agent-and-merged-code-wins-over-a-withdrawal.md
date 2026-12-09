---
status: accepted
date: 2026-12-09
decision-date: 2026-12-09
deciders: Adam Dąbkowski
supersedes:
superseded-by:
refines:
---
# ADR-0082 Work is withdrawn in the chat with the agent, and merged code wins over a withdrawal

## Context and Problem Statement
An intake or a piece of work sometimes turns out unnecessary. People do not move tickets to Done
(ADR-0081), and every decision is made in the chat with the agent. The roadmap already has the
row state `dropped` (ADR-0044), and an issue can be closed as `not_planned`, but no skill guides a
withdrawal, and a parallel session may be finishing a pull request for the work being withdrawn.

How is work withdrawn at any stage without drifting from the code?

## Decision Drivers
- a withdrawal is an intent like any other: in the chat, with the agent
- withdrawn work must not reach `main`
- the reporter learns who withdrew it and why
- no new states in Jira

## Considered Options
1. An intent in the chat: the agent closes the pull requests, then the issue (`not_planned`) or
   the row (`dropped`); the bot projects Done (Won't Do)
2. A Withdrawn state in Jira, set by the draft's author
3. Closing the issue or pull request by hand in GitHub, without the agent

## Decision Outcome
Chosen option: "1", because it keeps every decision in the chat, needs no new state and lets the
agent keep the order of steps.

- **Intent.** The router (`af-factory`) recognises "withdraw" for a Jira ticket, an issue or a
  roadmap row; the agent asks for the reason, shows the consequences and asks for a confirmation.
- **By kind.**
  - An intake with its intake issue: close the intake pull request, close the issue as
    `not_planned` (`af-intake`).
  - A Bug: close the pull requests with `Closes #N` and take them out of the merge queue, close
    the issue as `not_planned` (`af-triage`).
  - A story or a task: close its pull requests, set the row `dropped` with the reason in a small
    roadmap pull request merged through `af-merge` (`af-roadmap`).
  - An epic: its `E` row and its unfinished rows `dropped`; finished tickets stay Done.
  - A Jira draft the bot has not registered is outside the platform; its author moves it back to
    New or leaves it.
- **Precedence.**
  1. Code merged into `develop` wins: withdrawing work already there (also in part) is not a
     withdrawal; the agent offers to close the work on what exists, or a revert as new work.
  2. A withdrawal closes the pull requests and empties the merge queue first, then the issue or
     the row.
  3. `af-pr` and `af-merge` check before they start that their source (intake issue, issue, row)
     is not withdrawn; this stops a parallel session that is finishing a pull request.
  4. `dropped` wins over a claim: a live branch does not bring back In Progress.
  5. Done is monotonic: reopening a withdrawn issue only raises an alarm; a change of mind is a
     new intake.
- **Who.** A person with write access to the repository; the agent records "withdrawn by X (on
  behalf of Y)" and the reason; with Jira, the bot comments on the ticket.
- **Core changes.** The intent in the router and in `af-intake`, `af-roadmap` and `af-triage`; the
  check in `af-pr` and `af-merge`. The row state `dropped` already exists. The rule holds with or
  without an external tracker.

### Consequences
- Good: one way for every kind of work; no drift from the code.
- Bad: a product owner without the chat has to ask someone on the team.
- Bad: changes in several core skills.

### Confirmation
- Evals of the scenarios: an intake withdrawn before and during intake, a Bug with an open pull
  request, a story with a pull request, an epic partly done, and a withdrawal while a parallel
  session prepares its pull request (US-40).

## Pros and Cons of the Options

### 1. Intent in the chat
- Good: the agent keeps the order and handles races.
- Bad: needs changes in the skills.

### 2. Withdrawn state
- Good: the author does it alone in Jira.
- Bad: a new state needs an administrator, and it does not cover work already in the repository.

### 3. By hand in GitHub
- Good: no change in core.
- Bad: nothing keeps the order; a withdrawn pull request may reach `main`.

## More Information
- Related: FR-51 (CR-015), ADR-0002, ADR-0033, ADR-0044, ADR-0078, ADR-0081; roadmap E8 (US-40).
- Migrated from vault:ADR-0036 (accepted in the vault on 2026-12-09).
