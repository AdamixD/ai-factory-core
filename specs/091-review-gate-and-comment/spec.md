# Feature Specification: Review rounds on the delta, deferred findings, a strict review gate and a review comment

**Feature Branch**: `feat/91-review-gate-and-comment`

**Created**: 2026-12-02

**Status**: Draft

**Input**: Issue #91: implement ADR-0041 (accepted 2026-12-02 in #95). Closes #74 (a last round
`blocked` passes the gate) and #92 (findings deferred from the review of ADR-0041). Cites FR-19,
NFR-07, NFR-08; ADR-0008, ADR-0010, ADR-0019, ADR-0022, ADR-0030, ADR-0037, ADR-0040, ADR-0041.

## Clarifications

### Session 2026-12-02 (maintainer, decision cards)

- Q: In a delta round, who decides whether an earlier P2 or P3 finding is still there (#92
  R3-1)? → A: The axis reviewer. It receives every previous finding of its axis (P0–P3) and
  returns `fixed` or `still open` for each. The orchestrator copies the ones still open into the
  current round, and their earlier rows get `carried: R<n>-<m>`.
- Q: Pull requests open when this gate lands? → A: The gate applies to every pull request at
  once. An open pull request completes its record with a commit that changes only
  `review.md`. There is no format version marker.
- Q: Where does the review comment run? → A: In core's CI and in the products' managed CI
  (ADR-0041).

## User Scenarios & Testing *(mandatory)*

### User Story 1 - The gate rejects a record that claims what it cannot show (Priority: P1)

A maintainer merging a full-path pull request knows that the last review round passed, or that
they overrode every blocking finding. Every `fixed in` names a real fix on the branch. The
review covered the axes the changed files require.

**Independent Test**: `python3 -m unittest scripts.tests.test_check_review_record` covers every
rule of ADR-0041 "Gate", including the record of `specs/061-ui-review-gates/` at #71.

**Acceptance Scenarios**:

1. **Given** a last round `Verdict: blocked` whose P1 is `fixed in <sha>`, **When** the check
   runs, **Then** it fails: no `fixed in` in the last round, and a blocked last round needs
   every P0/P1 `overridden`.
2. **Given** an earlier round's `fixed in <sha>` where `<sha>` changes only `review.md`, is not
   on the branch, or comes before that round's SHA, **When** the check runs, **Then** it fails
   and names the finding.
3. **Given** rounds numbered 1, 3, or two rounds on one SHA, **When** the check runs, **Then** it
   fails.
4. **Given** a round without `Verdict:`, `Axes:` or `Reviewers: <subagent|sequential>, <model>`,
   or a fourth round without `Escalated:`, **When** the check runs, **Then** it fails.
5. **Given** an earlier round with an `open` P0 or P1, a `carried:` that names no row of the
   next round or a row of lower severity, or a P0/P1 `deferred`, **When** the check runs,
   **Then** it fails.
6. **Given** a last round with an `open` P2, **When** the check runs, **Then** it fails; an
   `open` P3 or a `deferred: #<n>` P2 passes.
7. **Given** a change to `stacks/react/template/src/**` (class `ui`) whose rounds never ran axis
   `ui`, **When** the check runs, **Then** it fails.

### User Story 2 - The lean path has a checkable review trace (Priority: P1)

A lean pull request (only `docs/`) cannot merge without a review line in its description.

**Independent Test**: unit tests with a description passed through the environment.

**Acceptance Scenarios**:

1. **Given** a lean pull request whose description has
   `Review: round 2 at <sha>, verdict pass with remarks`, `<sha>` on the branch and only
   merges after it, **When** the check runs, **Then** it passes.
2. **Given** no such line, a SHA not on the branch, a commit after the SHA that changes a file,
   or the verdict `blocked` without an `overridden:` for every P0 and P1, **When** the check
   runs, **Then** it fails.
3. **Given** the description in CI, **When** the workflow passes it to the check, **Then** it
   travels through an environment variable, never interpolated into a `run:` script.

### User Story 3 - Review rounds end by rule (Priority: P1)

An agent running `af-code-review` reviews round 1 on the whole range. Later rounds cover only
the delta and give each reviewer the previous findings of its axis. It stops at `pass` or
`pass with remarks`. After round 3 it asks the maintainer instead of running round 4. `af-pr`
puts the P2 and P3 findings the author does not fix into one Task issue.

**Independent Test**: evals of `af-code-review` and `af-pr` (`skills/*/evals/evals.json`).

**Acceptance Scenarios**:

1. **Given** a previous round, **When** `af-code-review` runs again, **Then** the range is
   `<previous SHA>..HEAD` and each reviewer gets the previous findings of its axis.
2. **Given** round 3 `blocked`, **When** asked to review again, **Then** the skill stops and asks
   the maintainer to override or to allow round 4 (recorded as `Escalated:` with their words
   verbatim).
3. **Given** a round `pass with remarks` with open P2 findings, **When** `af-pr` prepares the
   pull request, **Then** it creates one issue of type Task listing them and records
   `deferred: #<issue>`.

### User Story 4 - The review result is visible in the pull request (Priority: P2)

A maintainer opening a pull request sees one comment "AI review (advisory)". It shows the
verdict per axis, the mode and declared model, open, deferred and overridden findings, the
gate result, findings overridden or deferred in earlier rounds, earlier rounds folded away, and a
link to `review.md` at the head SHA (the commit that holds the record).

**Independent Test**: `scripts/tests/test_review_summary.py`; a CI run on this pull request
shows the comment.

**Acceptance Scenarios**:

1. **Given** the same record twice, **When** `review_summary.py` renders it, **Then** the output
   is byte-for-byte equal.
2. **Given** any record, **When** rendered, **Then** the text contains `<!-- af-review -->` and its own wording
   never says "approved" (finding text is quoted as recorded).
3. **Given** a second CI run, **When** the job posts, **Then** it edits the existing marked
   comment instead of adding one.
4. **Given** a product made by `factory init`, **When** its CI is read, **Then** it has the same
   job and the script is a managed file.

### Edge Cases

- A pull request from a fork: the comment job skips (read-only token); the gate still runs.
- A record whose table escapes `|` as `\|`: parsed as today.
- A round with `No findings.`: no table; the verdict must be `pass`.
- A base merged into the branch after the last round: merge commits and base commits are
  allowed after the reviewed SHA, as today.
- `Review record` on `main` or from `sync/` branches: skipped, as today (the `sync/` rule
  belongs to F1.19).

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: `check_review_record.py` MUST enforce every rule of ADR-0041 "Gate" on the full
  path, and the review line on the lean path.
- **FR-002**: The record format (`references/review-record.md`) MUST define the `Reviewers:`
  line, the `Escalated:` line and the statuses `carried: R<n>-<m>` and `deferred: #<issue>`.
- **FR-003**: `af-code-review` MUST run delta rounds with the previous findings of each axis.
  The reviewer MUST judge previous P0–P3 findings (#92 R3-1). The skill MUST stop at
  `pass` / `pass with remarks` and escalate after round 3. `agents/af-reviewer.md` MUST
  return the status of previous findings.
- **FR-004**: `af-pr` MUST create the deferred Task issue and write the lean review line in
  the exact format the check reads.
- **FR-005**: `scripts/ci/review_summary.py` MUST render the comment deterministically. A CI
  job `Review summary` MUST post or edit it, with `pull-requests: write` in that job only, on
  `pull_request`, skipping forks. This MUST hold in core's `.github/workflows/review.yml` and in
  the products' managed `stacks/common/managed/review.yml`; the script MUST be managed.
- **FR-006**: A change request (CR-001, through `af-requirements`) MUST add FR-25, which replaces
  FR-19 with the rules above, the lean path line and the comment; FR-19 becomes `deprecated` only
  when the maintainer accepts CR-001.

### Key Entities

- **Round**: heading ``## Round <n> – <date> – `<sha>` ``, lines `Escalated:` (round > 3),
  `Axes:`, `Reviewers:`, a findings table or `No findings.`, `Verdict:`.
- **Finding status**: `open` | `fixed in <sha>` | `overridden: <reason>` | `carried: R<n>-<m>` |
  `deferred: #<n>`.

## Success Criteria *(mandatory)*

- **SC-001**: All unit tests and every CI job pass. The tests include one case per gate rule
  and the 061 record (fails).
- **SC-002**: This pull request's own record follows the new format and passes the new gate.
- **SC-003**: The comment appears on this pull request, and a second run edits it.

## Assumptions

- The check reads the description from the environment variable `PR_BODY`. Without it, the
  lean path fails with a message that names the variable. The local `af-pr` run passes the
  draft through it.
- File classes come from `.factory/file-classes.json` at HEAD. Without the file, only `spec`
  and `standards` are required.
- `gh` and GitHub are not used by the check. Issue numbers in `deferred:` are not looked up.

## Sources *(mandatory)*

| Source | Version / date | Used for |
|---|---|---|
| ADR-0041 | accepted 2026-12-02 (#93, #95) | every rule |
| Issue #74 | open | US1 scenario 1 |
| Issue #92 | open | R3-1 (FR-003), R3-2 |
| Vault review "Review PoC-readiness core 2026-12-02" (lens A) | 2026-12-02 | gate gaps T1–T6 |
| Maintainer decision cards | 2026-12-02 | Clarifications |
