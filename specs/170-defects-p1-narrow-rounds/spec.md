# Feature Specification: User-visible defects at least P1, and narrow review rounds after the third

**Feature Branch**: `feat/170-defects-p1-narrow-rounds`

**Created**: 2026-12-05

**Status**: Draft

**Input**: Issue #170 (type Task): Implement ADR-0056 (accepted 2026-12-05, issue #169, pull
request #171). Grounded input: ADR-0056 itself, decided in a grilling session with the
maintainer on 2026-12-05 (issue #165, pull request #166), and the formula-maker pilot metrics
(vault task F1.11). Cited: ADR-0010, ADR-0030, ADR-0034, ADR-0037, ADR-0040, ADR-0041,
ADR-0043, ADR-0054, ADR-0056, FR-25, FR-27.

## Clarifications

### Session 2026-12-05 (maintainer, grilling of ADR-0056)

The ADR records each answer; they are repeated here as the grounded input of this feature.

- Q: How is a defect the user sees graded? → A: At least P1, whatever reference found it
  (`axis-ui.md` steps 5 and 6 included); P0 when it breaks a MUST rule or an acceptance
  criterion. A user-visible defect is delivered behaviour of this story or an earlier one that
  breaks an FR, an NFR, an acceptance criterion or a UX MUST rule, observable by its user (in
  core: the product team using a script, a skill or a check).
- Q: What is not a defect? → A: A gap that a later roadmap item plans; the reviewer cites the
  item and the finding keeps its severity.
- Q: Where may a P1 go when it is not fixed in the pull request? → A: Overridden as before, or
  to a Bug: status `bug: #<issue>: <the maintainer's or product owner's words, verbatim>`,
  P1 only, asked for by `af-code-review`, the issue a Bug through `af-triage` (ADR-0034). P0
  cannot use it; P2 and P3 keep `deferred:`.
- Q: What happens after round 3? → A: Only P0 and P1 fixes are committed; P2 is deferred, P3
  deferred or left open, so a passing round 3 ends the review. A round 4 runs only after a
  blocked round 3, or after a commit after a passing round 3 that changes more than the
  record; one `Escalated:` covers rounds 4 and 5, each round after the fifth needs its own.
- Q: What does a round after the third review? → A: It is narrow (`Scope: narrow`): the delta
  with the previous findings; only a P0 or P1 in lines the delta changes blocks, plus a new P0
  anywhere; a new P2 or P3 is not fixed (P2 deferred, P3 deferred or open); a passing narrow
  round ends the review.
- Q: What does the gate check? → A: The record only, without network access: `Scope: narrow`
  after round 3, `Escalated:` on round 4 and after round 5, `bug:` only on a P1 with an issue
  and words, P2/P3 statuses after round 3. `af-pr` checks that every `bug:` issue exists and
  has the type Bug.
- Q: How are the requirements updated? → A: FR-25 through `af-requirements`: a change request
  replaces it by a new row; the maintainer accepts the change request separately.

## User Scenarios & Testing *(mandatory)*

### User Story 1 - A defect the user sees blocks its pull request (Priority: P1)

A reviewer of a product's branch finds delivered behaviour that a user sees as broken: a
control clipped by content running past its card (pattern `text-overflow`), or a filter that
misses a record the acceptance criterion requires.

**Why this priority**: in the pilot both such findings were graded P2, deferred, and came back
as defects at the prototype acceptance (formula-maker `014` R7-1, `020` R3-3).

**Independent Test**: the `af-code-review` evals `en-pilot-defects` and `en-planned-gap`.

**Acceptance Scenarios**:

1. **Given** a branch whose screen clips a button the story needs (`text-overflow`), **When**
   axis `ui` reviews it, **Then** the finding is P1 or P0 and the round is blocked.
2. **Given** a branch whose filter misses a record the acceptance criterion requires, **When**
   it is reviewed, **Then** the finding is P1 or P0.
3. **Given** a gap that a later roadmap item plans, **When** it is reviewed, **Then** no P0 or
   P1 finding calls it a defect; a finding about it cites the item.

---

### User Story 2 - A P1 may move to a Bug only on the maintainer's words (Priority: P1)

The maintainer does not want an open P1 fixed in this pull request.

**Why this priority**: without a place to go, a P1 that is not fixed now is either overridden
(and forgotten) or misgraded to P2 so that it can be deferred.

**Independent Test**: the `af-code-review` eval `pl-bug-question`, the `af-pr` eval
`en-bug-not-a-bug` and the tests of `check_review_record.py`.

**Acceptance Scenarios**:

1. **Given** an open P1 and the maintainer's "do not fix it in this pull request", **When** the
   agent continues, **Then** it marks nothing on its own and asks: fix, override with a
   reason, or a Bug issue through `af-triage` with the status `bug: #<issue>: <words>`.
2. **Given** a record with `bug: #N: …` whose issue #N is not of type Bug, **When** `af-pr`
   prepares the pull request, **Then** it refuses and names the finding and the issue.
3. **Given** a `bug:` status on a P2, or without an issue number, or without words, **When**
   CI `Review record` runs, **Then** it fails.

---

### User Story 3 - A long review ends by rule (Priority: P1)

A review reaches round 3, and the author keeps committing.

**Why this priority**: in the pilot 4 of 13 reviewed pull requests passed three rounds
(`014` took 8 rounds and 5 escalations); the product owner wrote the same narrowing rule by
hand each time.

**Independent Test**: the `af-code-review` eval `en-narrow-round`, the `af-pr` eval
`en-defer-narrow-remarks` and the tests of `check_review_record.py`.

**Acceptance Scenarios**:

1. **Given** a blocked round 3 and the maintainer's yes, **When** round 4 runs, **Then** it
   records the maintainer's words in `Escalated:`, records `Scope: narrow`, reviews only the
   delta, and leaves a new P2 in the delta unfixed for the deferred issue.
2. **Given** a round 5 after an escalated round 4, **When** CI checks the record, **Then** it
   passes without a second `Escalated:`; a round 6 without its own `Escalated:` fails.
3. **Given** a round after the third without `Scope: narrow`, or with a P2 not deferred,
   **When** CI checks the record, **Then** it fails.
4. **Given** a narrow last round, **When** CI posts the review comment, **Then** the comment
   names the scope and lists the findings moved to a Bug.

### Edge Cases

- A round 4 after a passing round 3 (a later commit changed more than the record) needs the
  same escalation as after a blocked round 3.
- A P1 found outside the delta of a narrow round is not reported; only a P0 anywhere is
  (ADR-0056 accepts it).
- The lean path has no record: its description carries `Scope: narrow` and `Escalated:` by the
  same round rules, and a blocked lean review passes with each P1 overridden or moved to a Bug.
- A finding moved from the deferred issue to a Bug at the stage gate stays as ADR-0054
  describes it ("moved to #N"); `bug:` is only for a P1 in its own pull request.
- An owner without issue types (ADR-0043) has no type Bug: `af-pr` refuses `bug:` there, so
  the P1 is fixed or overridden.
- Findings already deferred before this feature are not re-graded (the stage gate of
  ADR-0054 handles them).

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: `af-code-review` MUST grade a user-visible defect at least P1 (P0 when it breaks
  a MUST rule or an acceptance criterion), whatever reference found it, and MUST NOT grade a
  gap planned by a later roadmap item as a defect; the finding cites that item.
- **FR-002**: `references/axis-ui.md` steps 5 and 6 MUST lift their P2 cap for user-visible
  defects.
- **FR-003**: The status `bug: #<issue>: <words>` MUST be allowed for P1 findings only;
  `af-code-review` MUST ask the maintainer before using it, create the Bug through
  `af-triage` on their yes and copy their words verbatim (ADR-0037).
- **FR-004**: After round 3, `af-code-review` MUST run a round only after a blocked round 3 or
  a later commit that changes more than the record, with the maintainer's `Escalated:` on
  round 4 and on every round after the fifth; every round after the third MUST record
  `Scope: narrow`, block only on P0/P1 in its delta (a new P0 anywhere) and leave new P2/P3
  findings unfixed for deferral.
- **FR-005**: CI `Review record` MUST fail a record in which a round after the third lacks
  `Scope: narrow`; round 4 or a round after the fifth lacks `Escalated:`; a `bug:` status is on
  a finding that is not P1, names no issue, or has no words; a round after the third holds a P2
  not `deferred: #<issue>` or a P3 neither deferred nor `open`. A `bug:` P1 MUST count as
  resolved (a blocked last round passes with each P0 overridden and each P1 overridden or
  moved to a Bug). The lean path MUST apply the same round rules to the description.
- **FR-006**: CI `Review summary` MUST show `Scope: narrow` and the findings moved to a Bug.
- **FR-007**: `af-pr` MUST refuse a `bug:` status whose issue does not exist or is not of type
  Bug, and MUST defer the P2 (and the P3 not left open) of every round after the third.
- **FR-008**: The requirement FR-25 MUST be changed through `af-requirements` (a change
  request and a new row that replaces it); `docs/tech.md`, `AGENTS.md`,
  `references/review-record.md` and the reviewer agent MUST describe the new rules.
- **FR-009**: The tests and evals of ADR-0056's confirmation MUST exist and pass:
  `scripts/tests/test_check_review_record.py` with one case per gate rule (round 5 without
  `Escalated:` passes, round 6 without it fails, `bug:` on a P2 fails),
  `scripts/tests/test_review_summary.py`, the `af-code-review` evals `en-pilot-defects`,
  `en-planned-gap`, `en-narrow-round` and `pl-bug-question`, and the `af-pr` evals
  `en-bug-not-a-bug` and `en-defer-narrow-remarks` (a narrow round's new P2 deferred, not
  fixed).

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: Each gate rule of FR-005 has a test that fails on `develop` and passes after the
  change.
- **SC-002**: The six evals of FR-009 pass every expectation.
- **SC-003**: Replayed on the pilot, `014` R7-1 and `020` R3-3 would be P1 (shown by the
  `en-pilot-defects` eval on a fixture with the same two defect kinds), and `014` would need
  two escalations instead of five.

## Assumptions

- The reviewer's severity remains judgement; the gate checks only what the record states
  (ADR-0010, ADR-0041) and reads no issue type (no network).
- `gh issue view <n> --json issueType` reports the type where the owner has types (the router
  and `af-pr` already use it).
- The pilot product is not changed by this feature; it takes the rules with its next core
  update.

## Sources *(mandatory)*

| Source | Reference | Used for |
|---|---|---|
| ADR-0056 | `docs/adr/ADR-0056-user-visible-defects-at-least-p1-and-narrow-review-rounds-after-the-third.md`, accepted 2026-12-05 | the scope: severities, `bug:`, narrow rounds, gate, confirmation |
| #170 | issue, 2026-12-05 | files, tests and evals |
| ADR-0041, ADR-0054 | review rounds, statuses, gate; deferred findings at the stage gate | the rules this feature refines |
| ADR-0034, ADR-0040, ADR-0043 | `af-triage`, issue types | the Bug issue of `bug:` |
| FR-25 | `docs/requirements/requirements.md` | the requirement changed (CR-004) |
| AdamixD/ai-factory-formula-maker `specs/014-formula-editor/review.md` R7-1, `specs/020-version-approval/review.md` R3-3 | `develop` @ `aebb989` | the two pilot findings the evals reproduce |
