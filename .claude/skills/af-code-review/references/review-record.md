# Review record format

`specs/<feature>/review.md` holds every review round of one feature, oldest
first. CI `Review record` (`scripts/ci/check_review_record.py`) parses it, so
keep the shape exact.

```markdown
# Review record: <feature directory name>

## Round 1 – 2026-11-30 – `abc1234`

Axes: spec, standards, contract, ui

Reviewers: subagent, claude-opus-5-5

| ID | Severity | Axis | Location | Cites | Finding | Status |
|---|---|---|---|---|---|---|
| R1-1 | P1 | spec | docs/tech.md:12 | II | The merge train change is not in docs/tech.md. | fixed in `def5678` |
| R1-2 | P2 | standards | scripts/x.py:3 | GR-LOG-002 | Event name is free text. | carried: R2-1 |
| R1-3 | P1 | ui | web/src/features/orders/OrdersPage.tsx:20 | UX-ACT-01 | The order screen has two primary actions. | overridden: świadomie, druga akcja zniknie w F2 |

Verdict: blocked

## Round 2 – 2026-11-30 – `def5678`

Axes: spec, standards

Reviewers: subagent, claude-opus-5-5

| ID | Severity | Axis | Location | Cites | Finding | Status |
|---|---|---|---|---|---|---|
| R2-1 | P2 | standards | scripts/x.py:3 | GR-LOG-002 | Event name is free text. | deferred: #88 |
| R2-2 | P3 | spec | docs/tech.md:14 | – | "train" and "merge train" are mixed. | open |

Verdict: pass with remarks
```

Rules (CI `Review record`, `scripts/ci/check_review_record.py`, core ADR-0030 and core ADR-0041):

- Heading ``## Round <n> – <YYYY-MM-DD> – `<sha>` ``: `n` counts 1, 2, 3 … in order;
  the SHA (7 to 40 hex characters) is the HEAD the round reviewed, before the record
  commit, and no two rounds share one.
- `Escalated: <the maintainer's words, verbatim>`: first line of every round after the
  third.
- `Axes:` lists the axes that ran. There is no line about a UI review: axis `ui` is in
  `Axes:` when it ran (core ADR-0037). Together the rounds hold `spec`, `standards` and every
  axis the changed files require by their class; the last round holds those its own
  delta requires.
- `Reviewers: <subagent|sequential>, <model>`: how the axes ran and the model the tool
  reports (a declaration).
- Findings: the table of the skill's finding format, or the line `No findings.`
- Status: `open`, `fixed in <sha>` (backticks optional), `overridden: <reason>` with a
  non-empty reason given by the maintainer, copied verbatim in the language they used
  (core ADR-0037), `carried: R<n>-<m>` or `deferred: #<issue>`.
  - An earlier round has no `open` P0 or P1. Its `carried:` names a row of the next round
    with the same or a higher severity. Its `fixed in <sha>` names a commit on the
    branch, after that round's SHA, that changes more than this file.
  - The last round has no `fixed in` or `carried:` and no `open` P0, P1 or P2; an `open`
    P3 is knowingly dropped. `deferred:` is for P2 and P3 only.
- `Verdict:` `pass` (no findings), `pass with remarks` (only P2 or P3) or `blocked` (any
  P0 or P1), as set when the round ran; it is not rewritten when statuses change
  later. The last round may be `blocked` only when each of its P0 and P1 findings is
  overridden.
- After the last round's SHA the branch has only merge commits, commits of the base
  (brought in by a merge) and commits that change nothing but this file.
