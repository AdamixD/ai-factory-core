---
status: accepted
date: 2026-12-10
decision-date: 2026-12-10
deciders: Adam Dąbkowski
supersedes:
superseded-by:
refines: ADR-0041
---
# ADR-0096 `af-pr` writes a versioned execution record after the review gate, and its commit keeps the round

## Context and Problem Statement
FR-38 (CR-007) asks that, when a pull request is prepared, a script write the branch's execution record –
the tool, the models, the tokens or requests, the active and the waiting time and the start of each Spec Kit
step – from the agent's local session records and the branch's commits, into `specs/<feature>/usage.json`
(lean path: a line of the description), never written by the agent, unknown and not zero when a tool cannot
be measured, with work before the branch existed reported as unattributed, and without making a new review
round necessary (FR-48). ADR-0095 gives the measurement: `python3 scripts/session_sources` prints a
versioned branch summary (spec 468 `data-model.md`) and writes no file. US-19 (#237, FR-37) reads the record
for the dashboard's execution card.

Open were the record's format, its path, when it is written and by whom it is committed, where the step
starts come from when the session records do not show them, how the record commit relates to the review
gate (`check_review_record.py`, the state's `covers_head`, ADR-0041, ADR-0071), and whether products get it.
What is the execution record, and how does it reach the repository?

## Decision Drivers
- Measured, never self-reported (FR-38): the agent runs a command, it does not write the numbers.
- One stable, versioned shape for US-19, independent of how the measurement evolves.
- The record must not cost a review round, and must not open a way to slip code past the review.
- Unknown stays visible as unknown; the timeline has a start for every step the branch's history can show.
- `af-pr` is a product skill: its step must work in every product.
- No session content, session id or path outside the repository reaches a committed file.

## Considered Options
1. An own envelope around the summary's tool objects, written by a script at `af-pr` after the review gate
   and committed alone; a commit that changes only the record keeps the round; the step timeline from the
   sessions, else from the commits; the scripts managed in products.
2. The raw branch summary written as `usage.json` before the review, reviewed with the branch.
3. The record written by CI after the merge.
4. A flat record of its own (one usage block per tool, no attributed and unattributed parts).

## Decision Outcome
Chosen option: "1", because it gives US-19 one versioned file per feature that the agent cannot shape, at no
cost of a review round. Decided on 2026-12-10 in the feature grilling of #238 (US-20), answered by the
coordinating session as the maintainer's proxy; awaiting the maintainer's acceptance.

1. **Format.** `specs/<feature>/usage.json` is a JSON object (spec 238 `data-model.md`):
   `schema: "af-execution-record"`, `version: 1`, `feature` (the one spec directory the branch adds),
   `branch`, `base`, `head` (the SHA measured), `measured_at`, `away_minutes`, `summary_version` (the version
   of ADR-0095's summary), `tools` (the summary's tool objects unchanged), `steps` and `gaps` (the summary's,
   then the record's own). No totals across tools. `version` changes only on a breaking change of the
   envelope; a reader shows "no data" for an unknown `schema` or `version`.
2. **Step timeline.** `steps` lists specify, clarify, plan, tasks, analyze and implement, each
   `{step, at, source}`: the earliest invocation over every tool's sessions (`source` the tool); else the
   branch's commits by author date (`source: "commits"`): the first commit adding the feature's `spec.md`,
   `plan.md` or `tasks.md`, and for implement the first commit, at or after the tasks commit, that changes a
   path outside the spec directory; else `null` with a gap (clarify and analyze leave no file).
3. **Path and time.** The full path writes `usage.json`; the lean path, with no spec directory, puts the
   record's one-line form `Usage: …` (spec 238 `contracts/usage-line.md`) under "How it was checked", and
   the full path's description carries the same line. `af-pr` runs the script after its review gate, with
   `--base origin/<base>`, and again on every later preparation, rewriting the file. No CI check requires the
   line or validates the file for now.
4. **Who writes and commits.** `python3 scripts/execution_record.py write` writes the file; the agent never
   edits it. `af-pr` commits it alone, `chore: #<issue> record the execution record`. The script refuses
   `develop`, `main`, a detached head and a branch without exactly one new spec directory (exit 2); it never
   fails because nothing was measured.
5. **The round stays valid** (refines ADR-0041). A commit after the last round that changes nothing but
   `review.md` and `usage.json` of the record's spec directory keeps the round covering the head, in CI
   `Review record` and in the state's `covers_head`; a `fixed in` commit that changes only those files fixes
   nothing. A `usage.json` anywhere else is an ordinary change.
6. **Products.** `scripts/execution_record.py` and `scripts/session_sources/` are managed files of every
   product (ADR-0021, ADR-0022). Only counts, model names, step names, timestamps, statuses, the reasons of
   gaps, the spec directory's name, the branch and base names and the head SHA reach the record.

### Consequences
- Good: US-19 reads one file per feature with its own version; T-68's measurement can change behind
  `summary_version`.
- Good: preparing a pull request costs no review round, and nothing but the record can ride on that rule.
- Good: every branch has a timeline for the steps its commits show, whatever tool did the work.
- Bad: the record measures only the machine that runs `af-pr` (ADR-0095) and only up to that run; work after
  it, review rounds included, is missing until `af-pr` runs again.
- Bad: nothing but convention stops an agent from editing `usage.json` by hand; CI does not recompute it
  (it has no session records). The writer's shape and a reader that refuses unknown versions limit the harm.
- Bad: commit times approximate step starts; a step committed late looks late.

### Confirmation
- `scripts/tests/test_execution_record.py`: the record and the line on a temporary repository with
  synthetic session records, the commit fallback, the refusals, no session content in the output.
- `scripts/tests/test_check_review_record.py` and `scripts/tests/test_factory_status.py`: a record-only
  commit keeps the round; a commit that also changes code does not.
- The init smoke: a new product runs `python3 scripts/execution_record.py --help`.
- Review axis `spec` of US-19 checks that the dashboard reads this record.

## Pros and Cons of the Options

### 1. Envelope, after the review gate, managed
- Good: versioned for its reader; costs no round; works in products.
- Bad: one more record commit per preparation; the exemption is one more rule in the review gate.

### 2. Raw summary before the review
- Good: the reviewers see the numbers.
- Bad: stale after every round, so it must be rewritten anyway; it would need a round each time; its shape
  follows T-68's version.

### 3. CI writes it after the merge
- Good: never committed on the branch.
- Bad: CI has no session records, so it could write only the commit timeline; FR-38 places the record at the
  preparation of the pull request.

### 4. A flat record
- Good: simpler to read.
- Bad: drops the attributed / unattributed split that FR-38 asks for, and maps T-68's tested shape into a
  second one.

## More Information
- Refines ADR-0041 (which commits keep a round valid); builds on ADR-0095 (the measurement source).
- Related: FR-38, FR-37, FR-48, CR-007, ADR-0071, ADR-0021, ADR-0022; roadmap US-20 (#238), US-19 (#237),
  T-68 (#468), T-73 (#495); spec 238, spec 468.
