# Feature Specification: Review rules

**Feature Branch**: `feat/345-review-rules`

**Created**: 2026-12-08

**Status**: Draft

**Input**: Issue #345 (type Task, roadmap T-23, epic E4 #277): process fixes Part 3 of #203 –
A-8 scope-creep severity, a base merge with resolved conflicts, technical rounds. Decisions D1–D4
settled at the feature grilling with the maintainer on 2026-12-08 (relayed by the coordinating
session). R8-1 of #203 Part 3 is already closed by #227.

## Clarifications

### Session 2026-12-08 (feature grilling, the maintainer's answers)

- Q (D1): How severe is scope creep on axis `spec`? → A: behaviour outside the spec, its FRs or
  its Clarifications is P1; a file or a task that `plan.md` / `tasks.md` does not name but that
  serves the spec is P3.
- Q (D2): Does a merge of the base after the last round need a round? → A: only a merge whose
  tree differs from the automatic merge of its parents (resolved conflicts or edits in the merge
  commit) needs a round that reviews the resolution; a clean merge needs none. CI `Review record`
  detects it offline by comparing trees, on the full and on the lean path.
- Q (D3): How are rounds caused by CI failures or base merges counted? → A: a round whose delta
  is only a base merge with a resolution or a fix of a failing CI check, after a round that did
  not block, is a technical round: it records `Kind: technical – <ci|base merge>: <one sentence>`,
  is always narrow and does not count toward the three-round limit; at most two technical rounds
  need no escalation, a third and every later technical round needs `Escalated:`. The gate checks
  that the previous round is not blocked and that a `base merge` round's delta has no commit of
  the branch's own. Reason (the maintainer): without a limit, a large change presented as a CI
  fix would pass without his knowledge.
- Q (D4): Where is the decision recorded? → A: a new ADR-0071 (`proposed`) that refines ADR-0041
  and ADR-0056, and FR-25 updated through `af-requirements`. (FR-25 was already replaced by FR-30
  through CR-004; FR-30 is accepted, so the coordinator allocated FR-43 and CR-010: a change
  request whose new row replaces FR-30, both `proposed`.)
- Q (D5, at clarify): Do technical rounds exist on the lean path? → A: no – the lean path's
  `Review:` line counts every round and the escalation of ADR-0056 stays; only the merge rule of
  D2 is new there (the maintainer: "Techniczne tylko na pełnej").

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Scope creep graded by what it is (Priority: P2)

A reviewer on axis `spec` finds a change that the plan or tasks do not name. Behaviour outside
the spec blocks; a helper file the plan forgot to list does not.

**Why this priority**: today every such finding is P1 by the rule, while reviewers grade plan
drift P2–P3 by hand; the rule and the practice disagree (A-8).

**Independent Test**: the `af-code-review` eval of axis `spec` on a fixture with both kinds of
drift.

**Acceptance Scenarios**:

1. **Given** a diff that adds behaviour no spec FR, acceptance scenario or clarification asks
   for, **When** axis `spec` reviews it, **Then** the finding is P1.
2. **Given** a diff that adds a file or does a task that `plan.md` / `tasks.md` does not name
   but that serves the spec, **When** axis `spec` reviews it, **Then** the finding is P3.

---

### User Story 2 - A resolved base merge is reviewed (Priority: P1)

The author merges the base into the branch after the last round and resolves conflicts. The
content the reviewers saw changed, so CI asks for a round on the resolution; a clean merge passes
as before.

**Why this priority**: a resolution can change any file without review today (#98 round 5 was
held only because the author asked).

**Independent Test**: `scripts/tests/test_check_review_record.py` with repositories that merge
the base cleanly, with a conflict, and with an edit in the merge commit.

**Acceptance Scenarios**:

1. **Given** a record whose last round is followed by a clean merge of the base, **When**
   `Review record` runs, **Then** it passes.
2. **Given** a record whose last round is followed by a merge of the base with resolved
   conflicts, **When** `Review record` runs, **Then** it fails and names the merge commit and the
   need for a round.
3. **Given** a clean merge whose commit also edits a file, **When** `Review record` runs,
   **Then** it fails as in scenario 2.
4. **Given** a lean pull request whose `Review:` line is followed by a resolved merge, **When**
   `Review record` runs, **Then** it fails the same way.

---

### User Story 3 - Technical rounds do not eat the round limit (Priority: P1)

After a passing round, CI fails or the base must be merged with conflicts. The author runs a
technical round on that delta; it does not count toward the three rounds and needs no
escalation for the first two. A third technical round asks the maintainer.

**Why this priority**: on #98 rounds 4–8 came from CI and base merges and each needed an
escalation; on #340 a one-line Init smoke fix after round 3 needed one too.

**Independent Test**: `scripts/tests/test_check_review_record.py` cases for each gate rule, and
the `af-code-review` eval of a technical round.

**Acceptance Scenarios**:

1. **Given** rounds 1–3 (round 3 passing) and round 4 `Kind: technical – ci: …` with
   `Scope: narrow` and no `Escalated:`, **When** `Review record` runs, **Then** it passes.
2. **Given** two technical rounds after round 3 and a third one without `Escalated:`, **When**
   `Review record` runs, **Then** it fails; with `Escalated:` it passes.
3. **Given** a technical round right after a blocked round, **When** `Review record` runs,
   **Then** it fails: fixes of findings are a review round.
4. **Given** a `base merge` technical round whose delta has a non-merge commit of the branch
   (other than the record), **When** `Review record` runs, **Then** it fails.
5. **Given** two technical rounds between review rounds 2 and 3, **When** `Review record`
   runs, **Then** the next review round counts as the third (no `Escalated:`, no `Scope: narrow`).
6. **Given** a technical round with a P2 that is not `deferred: #<issue>`, **When**
   `Review record` runs, **Then** it fails as for a narrow round.

### Edge Cases

- An octopus merge or a merge whose parents cannot be re-merged offline counts as resolved.
- A merge of the base that re-creates the content of the earlier reviewed head (the merge train
  updates the branch with `merge=union` registers) is clean when git's own merge gives its tree.
- A technical round as round 1: fails – there is nothing to be technical after.
- A `Kind:` line with an unknown kind or without the sentence: fails with the expected form.
- The lean path keeps one `Review:` line; it has no history of rounds to count technical rounds
  in, so its round number counts every round as before (see Assumptions).
- A record that predates this feature (no `Kind:` lines) is read exactly as before.

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: `af-code-review`'s axis `spec` MUST grade behaviour outside the spec, its FRs or
  Clarifications P1 and a file or task unnamed in `plan.md` / `tasks.md` that serves the spec P3.
- **FR-002**: CI `Review record` MUST fail when, after the last reviewed SHA (full path: the last
  round; lean path: the `Review:` line), the branch has a merge commit whose tree differs from the
  automatic merge of its parents, or a merge with more than two parents, naming the commit.
- **FR-003**: A round MAY carry `Kind: technical – <ci|base merge>: <sentence>`; the check MUST
  reject another kind or an empty sentence.
- **FR-004**: A technical round MUST follow a round that is not `blocked`, MUST carry
  `Scope: narrow`, and MUST obey the narrow-round rules for P2 and P3 (ADR-0056).
- **FR-005**: A `base merge` technical round's delta from the previous round MUST contain no
  non-merge commit of the branch other than commits that change only the record.
- **FR-006**: Technical rounds MUST NOT count toward the three-round limit: `Scope: narrow` and
  `Escalated:` of review rounds follow the count of review rounds only.
- **FR-007**: The first two technical rounds of a record MUST NOT need `Escalated:`; the third
  and every later technical round MUST carry its own `Escalated:`.
- **FR-008**: `af-code-review` MUST describe when a round is technical, how it reviews a merge
  resolution, and that it asks the maintainer before a third technical round; `af-pr` MUST state
  that a resolved base merge needs a round.
- **FR-009**: The review comment (`review_summary.py`) MUST show a technical round's kind.
- **FR-010**: ADR-0071 (`proposed`) MUST record D1–D3 and D5 and refine ADR-0041 and ADR-0056;
  CR-010 and FR-43 (`proposed`, replacing FR-30) MUST state the merge rule and technical rounds;
  `review-record.md` and `docs/tech.md` MUST describe them (`CHANGELOG.md` is written at release).

### Key Entities

- **Review round**: a heading, optional `Escalated:`, `Kind:` and `Scope:` lines, axes,
  reviewers, findings, verdict; numbered 1, 2, 3 … in order.
- **Technical round**: a round with `Kind: technical – <ci|base merge>: …`; numbered with the
  others, counted apart.
- **Resolved merge**: a merge commit whose tree is not git's automatic merge of its parents.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: Replaying #98's history under the new rules, rounds 4, 5 and 8 (CI and base merge)
  need no escalation, so the review needs at most 2 escalations instead of 5.
- **SC-002**: Every new gate rule has one passing and one failing case in the check's tests.
- **SC-003**: A resolved base merge after the last round never passes CI unreviewed.
- **SC-004**: Records written before this feature pass or fail exactly as before.

## Assumptions

- On the lean path a technical round is not distinguished (D5): the `Review:` line's round number
  counts every round and the escalation rules of ADR-0056 apply unchanged; only the merge rule
  (FR-002) is new there. Lean pull requests change only `docs/`, so long reviews are rare.
- `git merge-tree --write-tree` (git 2.38 or later) is available in CI and locally; with an older
  git the check reports that it cannot verify the merge and fails.
- Whether a `ci` round's delta really only fixes CI is the reviewer's judgement; the gate checks
  only the record and the escalation limit.
- No edit of `scripts/merge-pr.sh` or `scripts/update-pr-branch.sh` (track B owns them).

## Sources *(mandatory)*

| Source | Reference | Used for |
|---|---|---|
| #345 | 2026-12-08 | the item, scope and acceptance |
| #203 | Part 3 | A-8, base merge, technical rounds |
| #98 | description, rounds 4–8 | the evidence for technical rounds |
| ADR-0041 | accepted | delta rounds, stop rule, gate |
| ADR-0056 | accepted | narrow rounds, escalation, P2/P3 after round 3 |
| ADR-0030 | accepted | axes and the review record |
| ADR-0019 | accepted | the lean path |
| FR-30 | `docs/requirements/requirements.md` | the review requirement FR-43 replaces (CR-010) |
