---
status: accepted
date: 2026-12-10
decision-date: 2026-12-10
deciders: Adam Dąbkowski
supersedes:
superseded-by:
refines: ADR-0081
---
# ADR-0102 tracker-sync owns the Jira description, which mirrors the issue body, and a person's edit becomes a comment

## Context and Problem Statement
`tracker-sync` (FR-49, ADR-0078) writes one sentence and a link into a ticket's description when it creates the
ticket, and spec 429 FR-009 forbids any later change. In core's project `AF` the maintainer found summaries cut at
255 characters (AF-103): long roadmap Items were the only place in Jira that said what the work is. T-81 (#522)
shortens Items to at most 80 characters, so a ticket then says almost nothing in Jira unless its description carries
the scope. A description a person may also edit has two owners and drifts from the repository, the one source of the
work (ADR-0078). Which text does the description hold, who owns it, and what happens to a person's edit and to a
body too long for Jira?

## Decision Drivers
- A person following the work in Jira reads its scope there, without opening GitHub.
- The repository stays the one source (ADR-0078); every field has one owner, without conflicts.
- Nothing a person writes in Jira is lost.
- Nothing is cut: a cut text misleads (AF-103).
- The bot stays deterministic, standard-library only and cheap per run (spec 424, spec 429).

## Considered Options
1. The bot owns the description: the issue body 1:1 (converted to the Atlassian document format) and a footer; a
   person's edit becomes a comment and the description is restored, with ADR-0081's fuse; bodies at most 30,000
   characters, never cut.
2. The description stays as written at creation (spec 429 FR-009); the scope is read on GitHub.
3. The bot writes the description only while nobody has edited it; after a person's edit the field is theirs.
4. The bot writes a summary of the body (its first section, or a cut text) instead of the whole body.

## Decision Outcome
Chosen option: "1", because it puts the scope into Jira while keeping one owner per field and losing nothing.

- The description of every ticket the bot registers (an `E`, `US-` or `T-` roadmap row, a Bug issue) is its issue's
  body converted from GitHub Markdown to the Atlassian document format, then a rule and the footer "Mirrored by
  tracker-sync from <Ref> (<origin>). The repository owns this description, the summary, the state and the label
  (ADR-0078, ADR-0081, ADR-0102): change the work there; an edit here becomes a comment. Comments here are welcome."
  A row without an issue: its Item and Notes. An intake ticket keeps the person's description (FR-53).
- The register keeps, per Ref, a fingerprint of the computed document and one of the description as Jira returned it
  after the write. Every run reads the descriptions in its search; it writes only when the source changed, and a
  description that no longer matches Jira's fingerprint is a person's edit.
- A person's edit becomes one comment holding their text, and the description is restored. The third restore of an
  unchanged source within 7 days is not made: an alarm instead (ADR-0081's fuse). A changed source is always written.
- The first run that examines a ticket described before this decision backfills it; a description that is neither
  empty nor the bot's text becomes a comment first.
- An issue body has at most 30,000 characters and is never cut: `af-roadmap` and `af-triage` paraphrase and link
  instead of pasting; over the limit the ticket keeps its last description (a new ticket gets a note pointing to
  GitHub), the report warns and `check_consistency.py` lists the issue (drift `long-body`).
- This reverses spec 429 FR-009's "MUST NOT change the description after creation".

### Consequences
- Good: a ticket says what the work is; T-81's short titles lose nothing in Jira.
- Good: one owner per field: no merge of two texts, no silent drift; a person's text survives as a comment.
- Good: no write without a change; one extra read per written description.
- Bad: a person who wants to change the scope must edit the issue, not the ticket; the comment and the footer say so.
- Bad: the converter is code the bot carries (a subset of GitHub Markdown); what it cannot map stays text.
- Bad: the first run after the change (of any mode) writes every registered ticket's description once.

### Confirmation
`scripts/tests/test_tracker_sync_description.py` (the converter and its document validity, creation, backfill, no
rewrite, a body edit, a person's edit and its comment, the fuse, the limit, intake tickets untouched) against the
fake Jira that normalises stored descriptions as Jira does; `scripts/tests/test_check_consistency.py` for drift
`long-body`; the review of spec 523.

## Pros and Cons of the Options

### 1. The bot owns the description
- Good: the scope is readable in Jira and stays in step with the repository.
- Good: a person's edit is kept, as a comment, and the fuse stops a loop with a Jira automation.
- Bad: a converter and two fingerprints per Ref; descriptions are rewritten once at the backfill.

### 2. The description stays as written at creation
- Good: no new code, no writes.
- Bad: with short titles a ticket says nothing in Jira; people open GitHub or edit the description by hand, and the two
  drift apart.

### 3. The field becomes a person's after their first edit
- Good: a person may extend the description in Jira.
- Bad: two owners over time: once edited, the description silently stops following the issue, and nobody can tell
  which text is current.

### 4. A summary of the body
- Good: shorter descriptions, no limit to handle.
- Bad: a cut or chosen part is what AF-103 showed to mislead; choosing the part is a rule the body's authors must
  learn.

## More Information
- Refines ADR-0081 (owned fields and the fuse, applied to the description).
- Related: FR-49, FR-53, FR-57, ADR-0078, ADR-0079; spec 429 FR-009 (reversed), spec 523; US-50 (#523), T-81 (#522);
  the requirement of this decision is FR-62, added by change request CR-023.
