---
status: proposed
date: 2026-12-12
decision-date:
deciders: Adam Dąbkowski
supersedes:
superseded-by:
refines: ADR-0041
---
# ADR-0121 The maintainer's status decisions are recorded by one command whose mechanical check reviews the status pull request

## Context and Problem Statement
Only the maintainer accepts or rejects an ADR, a change request or a requirement's wording (constitution:
Decisions Are Recorded; ADR-0100). On 2026-12-12 the lead recorded four such decisions by hand (#678, #682,
#684). Each recording took the same eight steps:
1. a Task under the epic;
2. a comment with the maintainer's quoted words under the item's issue;
3. a `docs/` branch;
4. the ADR's status, decision date and index row;
5. the change request's status;
6. every requirement it names, amended in place by its quoted text, with the Source extended;
7. the checks;
8. the lean description with a review line.

Each recording took about an hour, and a wrong word in a requirement would reach every spec that cites it.
The review was a self-review by the lead, because ADR-0041 asks for a `Review:` line on the lean path and an
af-code-review round adds nothing to a change that only copies the change request's own text. How are these
decisions recorded and reviewed?

## Decision Drivers
- Statuses come only from the maintainer's own words, kept verbatim.
- A requirement changes exactly as its accepted change request says, and nothing else does.
- The record reaches the merge train with the same checks as any pull request.
- Products have the same registers and the same need.

## Considered Options
1. One command, `scripts/accept_records.py`.
   - It previews the decision, and with `--yes` records it up to an open lean pull request.
   - It refuses without the maintainer's words.
   - Its mechanical check reviews the pull request.
2. The same command up to a local commit, with `af-pr` and an af-code-review round opening the pull request.
3. Keep the manual steps, with a checklist in `af-adr` and `af-requirements`.

## Decision Outcome
Chosen option: "1", decided by the coordinating session as product-owner proxy on 2026-12-12 ("1–5 yes",
the answers to the design questions of T-109, #694, an item the maintainer chose that day with "1, 2, 3"),
because the command reproduces the manual records byte for byte and a machine
compares a requirement with its change request's quoted text better than a reader.

- **Shape.** `scripts/accept_records.py ID… --words "<words>"` plans from `origin/develop` and prints every
  edit, the Task, the comment, the branch, the title and the description. It changes nothing without
  `--yes`. With `--yes` it opens or reuses the Task ("Record the acceptance of …" or "Record the rejection
  of …"), comments once under the item's issue, writes the edits in its own worktree, checks them, commits,
  pushes and opens the lean pull request. The merge stays with af-merge.
- **Refusals.** It refuses everything, before any write, without the words, or on:
  - an unknown ID, or one that is not `proposed`;
  - an item it cannot determine;
  - an amendment whose quoted text does not occur exactly once;
  - a requirement that the request names but does not quote (`--edit` or `--no-amend` settles it);
  - a `gh` user without write access.

  The lead runs it in the session where the maintainer spoke. A worker never does (ADR-0100).
- **Review.** For a pull request this command opened, its mechanical check is the review that ADR-0041 asks
  of the lean path. The verdict is `pass` only when all of these hold:
  - the files read back as planned, and every replaced text is gone;
  - the diff stays under `docs/adr/` and `docs/requirements/`;
  - `check_doc_ids.py`, `check_roadmap.py`, the citation tests, `check_spec_artifacts.py`, `check_commits.py`
    and `check_review_record.py` pass.

  The description then carries `Reviewers: scripts/accept_records.py (mechanical check)` and the line
  `Review: round 1 at <sha>, verdict pass`. A failing check stops before the push. Any other change on such
  a branch is reviewed as ADR-0041 says.
- **Drift.** The consistency check exempts these Tasks from `no-row`, as it exempts the withdrawal Task
  (ADR-0076, ADR-0082).
- **Products** receive the command as a managed copy, and af-adr and af-requirements name it.

### Consequences
- Good: a status decision is one command and one confirmation, and a requirement's text cannot drift from
  its change request.
- Good: the checks run before the push, so the train gets a green pull request.
- Bad: a change request that does not quote its text change (`"A" becomes "B"`, `gains "X"`) needs an
  explicit `--edit`. Writers of change requests are nudged to quote.
- Bad: a reviewer reads the description, not a review record. The mechanical check is only as good as the
  quoted text.

### Confirmation
`scripts/tests/test_accept_records.py` covers:
- the preview, the refusals, acceptance, rejection, replacement, superseding and `--yes` against a fake `gh`;
- a check that blocks the push;
- the replays of #678, #682 and #684 from their parents, which give the merged registers byte for byte.

`scripts/tests/test_check_consistency.py` checks the `no-row` exemption.

## Pros and Cons of the Options

### 1. One command up to the pull request, with a mechanical review
- Good: one step for the lead, and the same record every time.
- Bad: a new reviewer kind on the lean path.

### 2. Up to a local commit, then af-pr and af-code-review
- Good: no new reviewer kind.
- Bad: an agent review of a text copy costs a round and adds nothing the comparison does not; two more
  steps.

### 3. Manual steps with a checklist
- Good: no code.
- Bad: an hour per decision, and errors that only a reader catches.

## More Information
- Refines ADR-0041 (who reviews a lean pull request that only records a status decision).
- Related: ADR-0019 (lean path), ADR-0076 (consistency check), ADR-0082 (`withdraw.py`, the model of preview
  and `--yes`), ADR-0100 (gated steps in the lead's session), ADR-0043 (typed issues); spec 694, roadmap
  T-109.
