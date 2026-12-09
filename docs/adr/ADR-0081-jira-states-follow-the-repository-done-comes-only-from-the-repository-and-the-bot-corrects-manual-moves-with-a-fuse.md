---
status: accepted
date: 2026-12-09
decision-date: 2026-12-09
deciders: Adam Dąbkowski
supersedes:
superseded-by:
refines:
---
# ADR-0081 Jira states follow the repository: Done comes only from the repository, and the bot corrects manual moves with a fuse

## Context and Problem Statement
A ticket in Jira shows the state of the work computed from the repository, and a person must not
move it to Done. Without administrator rights no transition can be blocked and no resolution can
be added. A hotfix has two pull requests for one issue (ADR-0065), and an issue is sometimes
closed by several pull requests.

Which states does the bot set, when is a ticket Done, and what happens to a manual move?

## Decision Drivers
- one Done rule, without a hotfix exception and without changing the release process
- no false Done (a revert, several pull requests)
- works without an administrator and without recognising who made a change
- no tug of war with a person or a Jira rule

## Considered Options
1. Correction: the bot always moves a registered ticket to the state computed from the
   repository, with a fuse; Done comes from the last merged pull request on `main`
2. A block in the workflow ("Restrict who can move") and undoing a manual Done by its author
3. Report only: the bot does not correct manual moves, it shows the differences

## Decision Outcome
Chosen option: "1", because it is the only one that works without an administrator and with any
token, and the fuse prevents a loop.

- **States.** New, Refining, Ready for AI Intake Review (the only move a person makes), AI Intake
  Review, Approved Backlog, To Do, In Progress, In Review, Ready for Deployment, Done. No
  Withdrawn state (ADR-0082).
- **Done with code.** Issue N is closed as completed and the last merged pull request of issue N
  (the pull requests from a branch `<type>/N-…` and those with `Closes #N`) is an ancestor of
  `main`. Ready for Deployment: the issue is closed and its last pull request is only on
  `develop` (after the first release). Before the first release: Done when the issue closes. A
  hotfix meets the same rule.
- **Done without code.** A `T-` row in state `done`; an Epic when all its tickets are Done or its
  `E` row is `done`; a `dropped` row or a `not_planned` issue → Done (Won't Do); a `duplicate`
  issue → Done (Duplicate); an intake ticket → Done once handed over (ADR-0079). Done is
  monotonic.
- **Resolutions.** The defaults, from GitHub's `state_reason`: `completed` → Done, `not_planned`
  → Won't Do, `duplicate` → Duplicate. When a transition does not take a resolution, the reason
  goes into a comment.
- **fixVersion.** Only an existing version named after the tag; the bot never creates one.
- **Correction.** When a registered ticket's state differs from the computed one, the bot moves it
  through the available transitions (several steps if needed) and comments on the first
  correction; with no path, or when leaving Done would not clear the resolution, it only raises an
  alarm. **Fuse:** the third correction of a ticket within 7 days stops its corrections and raises
  an alarm; the counter resets after 7 days.
- "Always a quick release through `develop`" is not the default path for fixes; it is the
  maintainer's choice when `develop` holds nothing unreleased.

### Consequences
- Good: one rule for work and hotfixes; Jira always returns to the truth of the repository.
- Bad: a person can still click Done; the correction comes with the next run.
- Bad: the project must have the 10 states for the types in use (they cannot be added without an
  administrator); `bootstrap` reports a gap.

### Confirmation
- The bot's tests on the fake Jira: ordinary work, a hotfix, an issue with several pull requests,
  a revert, a `dropped` row, a manual Done and a correction loop (US-36).

## Pros and Cons of the Options

### 1. Correction with a fuse
- Good: no administrator, no recognition of the author.
- Bad: a short window with a wrong state.

### 2. Block in the workflow
- Good: a person has no Done button.
- Bad: needs a Jira administrator; undoing by author does not work with a personal token.

### 3. Report only
- Good: the simplest.
- Bad: Jira drifts from the repository; "only the bot sets Done" is not enforced.

## More Information
- Related: FR-49 (CR-015), ADR-0002, ADR-0065, ADR-0078, ADR-0079, ADR-0082; roadmap E8 (US-36).
- Migrated from vault:ADR-0035 (accepted in the vault on 2026-12-09).
