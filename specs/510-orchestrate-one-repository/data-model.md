# Data model: `af-orchestrate` for one repository (#510)

All records are Markdown files the lead writes in git's own directories (research §4); nothing is
committed. Paths below: `<wt-git>` is `git -C <worktree> rev-parse --git-dir`, `<common-git>` is
`git rev-parse --git-common-dir` of the lead's checkout.

## Brief – `<wt-git>/af-brief.md`

One per item in flight; the worker's start message is the same text.

| Section | Content | Rule |
|---|---|---|
| `# Brief: <roadmap ID> #<issue> <title>` | first line | the board's item key |
| `## Item` | roadmap ID, issue, issue type, branch type, worktree path, base `develop` | the branch follows GR-GIT-003 |
| `## Grounded input` | the grilling's `Q: … → A: …` pairs and the cited FR, NFR, ADR IDs | passed to the item's first step |
| `## Owns` | one path or glob per line, exclusive | checked against every in-flight brief (FR-002) |
| `## Shares` | one path per line with its mode: `append`, or `own rows: <IDs or row key>` | never conflicts |
| `## IDs allocated` | new ADR, FR, NFR, CR, T-, US- IDs from the lead, or `none` | ADR-0069; a worker allocates none |
| `## Stop points` | the four stop points (contract `brief-and-report.md`) | may be narrowed, never widened |
| `## Report` | the report format (contract `brief-and-report.md`) | at most 15 lines |
| `## Lead` | how the worker returns (its final message to the lead) | – |

**Validation** (the lead, before starting): every section present; `Owns` not empty; no `Owns`
entry overlaps (below); IDs allocated are free (`scripts/next_id.py` run by the lead).

**Overlap**: entries `a` (new brief) and `b` (an in-flight brief) overlap when `a == b`, when one is
a directory prefix of the other (`docs/` and `docs/a.md`), or when a file from `git ls-files` (plus
the literal paths of both entries) matches both as globs. `Shares` entries are skipped. The refusal
names the entry, the file and the other item's roadmap ID.

## Report – `<wt-git>/af-report.md`

The worker's last report, written by the lead when it receives it (a later report replaces it).

```text
Status: pr-ready | question | gate | blocked | review-failed
Pull request: #<n> (<checks>)        or   Commit: <sha> (no pull request yet)
Tests: <what ran, result>
Deviations: <from the brief, or none>
Questions: <each: context; options; recommendation – or none>
Context: <context used, e.g. 45%>
```

At most 15 lines; the labels in this order; continuation lines indented under `Questions:`.

## Item state (derived, the board)

| State | When |
|---|---|
| `waiting` | in the queue, no worktree |
| `running` | a brief and no report, or a report after which the lead resumed or restarted a worker |
| `question`, `gate`, `blocked`, `review-failed` | the last report's `Status:` |
| `pr-ready` | the last report's `Status: pr-ready`; the slot is free |
| `parked` | the lead parked it (the human's decision); the slot is free; the worktree stays |

Transitions: `waiting → running` (a slot is free); `running → <report status>`; `question | gate |
blocked | review-failed → running` (the lead answers, runs the gated step or resolves, and resumes
the worker); `pr-ready → running` (follow-up work, takes a slot again, clarify Q1); any → `parked`;
`pr-ready → (removed)` after the merge, when `scripts/clean_merged.py` removes the worktree.

A **slot** is held by every item in a state other than `waiting`, `pr-ready` and `parked`; at most
three, more only on the human's request in the lead's session. **Owned files** are held by every
item with a brief, `parked` and `pr-ready` included, until its worktree is removed; the overlap
check runs before the slot check.

## Queue – `<common-git>/af-queue.md`

```text
# Queue
1. <roadmap ID> #<issue> – <title>
   brief: <draft brief inline, indented> | issue only
```

Order is start order. A waiting item names its draft brief or only its issue, so a new lead session
can start it without asking the human again (clarify Q2).

## Skill-loaded policy (generator)

| Field | Source | Rule |
|---|---|---|
| `applies-to` | `POLICY.md` frontmatter | `always`, a list of file classes, or exactly `[skill:<name>]` |
| `Policy.skill` | parsed | the skill name or `None` |
| `Policy.applies_to` | parsed | `None` (always), the classes, or `()` for a skill-loaded policy |
| rendered file | each target | `<skills dir>/<name>/references/policy-<domain>.md`, body `rules_body` |

Errors: `skill:` with another entry; a name that is not a skill name; an unknown skill (build); a
skill whose source already has the rendered path (build).
