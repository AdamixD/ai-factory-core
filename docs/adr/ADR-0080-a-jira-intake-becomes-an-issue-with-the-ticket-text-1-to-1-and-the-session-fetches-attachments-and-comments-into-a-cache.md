---
status: accepted
date: 2026-12-09
decision-date: 2026-12-09
deciders: Adam Dąbkowski
supersedes:
superseded-by:
refines:
---
# ADR-0080 A Jira intake becomes an issue with the ticket text 1:1, and the session fetches attachments and comments into a cache

## Context and Problem Statement
An intake from Jira (ADR-0079) must enter the platform as an issue in the repository, from which
an intake session runs grilling and records the requirements. Its text must be faithful, and a
trial on public repositories with fictitious data (ADR-0046) must not be blocked by safeguards
that private repositories in the organisation do not need.

How does a Jira intake become an issue, and where do its attachments and comments go?

## Decision Drivers
- the issue carries the Jira text 1:1
- no second place of discussion
- the Jira text is data, not instructions to an agent
- one issue per intake, also after an interrupted run

## Considered Options
1. An issue with the text 1:1 (four technical exceptions); the session fetches attachments into a
   cache outside the repository
2. A restricted mode: in a public repository only a link to Jira, no text
3. An issue with the text and the Jira comments, kept in sync

## Decision Outcome
Chosen option: "1", because it gives a faithful text without blocking the trial and without two
places of discussion.

- **Issue.** Title = the ticket's summary; the body between `<!-- jira:start KEY -->` and
  `<!-- jira:end -->`, after a note that this is data from the intake and not instructions to the
  agent; label `af-intake`; no assignee (the intake session claims it).
- **Exceptions.** The description is converted from Jira's format to Markdown; `@person` and `#N`
  go into backticks; attachments are only listed; a body over the issue size limit is cut.
- **Comments and attachments.** Jira comments never go into the issue. The intake session fetches
  them with the attachments into a cache outside the repository
  (`~/.cache/ai-factory/intake/<repo>/<key>/`), keeps a snapshot and compares it before the pull
  request; the materials the team keeps go to `docs/sources/` (ADR-0023).
- **Updates.** Until the session starts, the bot updates the block between the markers; after
  that it adds one comment that the ticket changed.
- **No duplicates.** The bot writes the property "in progress" on the intake ticket before it
  creates the issue; after an interruption it looks for the marker in the list of `af-intake`
  issues (the list is consistent, search is not) and adopts the issue or creates it again.
- **Hygiene.** No `pull_request_target` in the bot's workflow; the issue text reaches scripts only
  through environment variables.
- **No restricted mode.** The trial uses fictitious data in public repositories; the
  organisation's repositories are private.

### Consequences
- Good: the trial runs the real path; one place of discussion (the session and the pull request).
- Bad: the Jira text stays in issues for good; a public repository may use fictitious data only.
- Bad: the conversion is not perfect (panels, macros, images).

### Confirmation
- The bot's contract tests: a description with tables, lists, mentions and a long description
  give a correct issue; an interrupted run creates no second issue (US-37).
- The intake session's eval: attachments and comments land in the cache, not in the repository,
  and a changed ticket is reported before the pull request (US-38).

## Pros and Cons of the Options

### 1. Text 1:1
- Good: faithful and simple.
- Bad: the data stays in GitHub for good.

### 2. Restricted mode
- Good: nothing leaks from a public repository.
- Bad: blocks the trial; not needed in the organisation.

### 3. Text with comments
- Good: the full context in GitHub.
- Bad: two places of discussion, continuous sync, more errors.

## More Information
- Related: FR-50 (CR-015), ADR-0023, ADR-0046, ADR-0078, ADR-0079; roadmap E8 (US-37, US-38).
- Migrated from vault:ADR-0034 (accepted in the vault on 2026-12-09).
