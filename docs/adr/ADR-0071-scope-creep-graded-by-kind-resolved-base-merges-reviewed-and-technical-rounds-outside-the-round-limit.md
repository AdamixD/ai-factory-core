---
status: accepted
date: 2026-12-08
decision-date: 2026-12-08
deciders: Adam Dąbkowski
supersedes:
superseded-by:
refines: ADR-0041, ADR-0056
---
# ADR-0071 Scope creep graded by kind, resolved base merges reviewed, and technical rounds outside the round limit

## Context and Problem Statement
The review of the first pilots (#203 Part 3, T-23 #345) found three gaps in the review rules of
ADR-0041 and ADR-0056:

- **Scope creep.** `skills/af-code-review/references/axis-spec.md` made everything beyond the
  tasks, the plan or the spec P1. Reviewers graded a helper file the plan forgot to name P2–P3
  by hand, so the rule and the practice disagreed (A-8).
- **Base merges.** A merge commit after the last round never needed a round (CI `Review record`,
  `af-pr`). Resolving conflicts changes content no reviewer saw; on #98 the author asked for
  round 5 only by choice.
- **Technical rounds.** On #98 rounds 4–8 came from CI failures and base merges, not findings,
  and each needed an `Escalated:` (ADR-0056); #340 needed one for a one-line Init smoke fix
  after a passing round 3. The maintainer was asked about the limit while nothing in the review
  was at stake.

How severe is scope creep, when does a base merge need a round, and how do rounds that only
follow CI or the base count?

## Decision Drivers
- A blocking severity should mean a behaviour change, not bookkeeping.
- Content that no reviewer saw must not reach `develop` unreviewed.
- The round limit asks the maintainer about long reviews, not about CI and merges.
- A change presented as a CI fix must not escape the maintainer's knowledge without bound.
- The gate checks the record and git offline (ADR-0010, ADR-0041).

## Considered Options
1. Scope creep split into behaviour (P1) and plan drift (P3); a round only for a merge whose
   tree is not git's own merge; technical rounds outside the limit, two before an escalation
2. As 1, with plan drift P2
3. As 1, with every merge of the base needing a round
4. As 1, with technical rounds without any limit
5. No change

## Decision Outcome
Chosen option: "1", decided by the maintainer at the feature grilling of T-23 on 2026-12-08.
It refines ADR-0041 (rounds, gate) and ADR-0056 (round limit, escalation, narrow rounds) and
applies in core and in products.

### Scope creep (axis `spec`)
- Behaviour that no FR, acceptance scenario or clarification of the spec asks for is P1
  (constitution I).
- A file or a task that `plan.md` or `tasks.md` does not name but that serves the spec is P3.

### Resolved base merges
- A merge commit after the last reviewed SHA (the last round on the full path, the `Review:`
  line on the lean path) keeps the review valid only when it has two parents and its tree is
  the tree git's own merge of them gives (`git merge-tree --write-tree`, offline). A merge with
  resolved conflicts or an edit, or with more parents, needs a round that reviews the resolution;
  CI `Review record` fails until it exists and names the merge.
- A clean merge, the merge train's update included, needs no round.
- The router's `feature.review.covers_head` follows the same rule.

### Technical rounds
- A round is technical when the previous round is not `blocked` and its whole delta is a fix of
  a failing CI check (`ci`) or a resolved base merge (`base merge`; the delta has no other commit
  of the branch). It records `Kind: technical – <ci|base merge>: <one sentence>` and
  `Scope: narrow`, and reviews as a narrow round (ADR-0056): only a P0 or P1 in the lines the
  delta changes blocks, plus a new P0 anywhere; new P2 and P3 findings are deferred.
- Technical rounds do not count toward the three review rounds: `Scope: narrow` and
  `Escalated:` of review rounds follow the count of review rounds, not the heading number.
- Two technical rounds need no escalation; the third and every later one needs its own
  `Escalated:` with the maintainer's words. A delta that also fixes findings or changes
  behaviour is a review round.
- The gate checks the `Kind:` form, the previous round's verdict, the escalation count and a
  `base merge` round's delta. Whether a `ci` delta only fixes CI is the reviewer's judgement.
- The lean path keeps one `Review:` line and no round history, so its round number counts every
  round as before; only the merge rule is new there (the maintainer at clarify, 2026-12-08).

### Consequences
- Good: plan drift no longer blocks; behaviour outside the spec still does.
- Good: a resolved merge is reviewed before it merges; a clean merge costs nothing.
- Good: replayed on #98, rounds 4, 5 and 8 need no escalation – two escalations instead of five.
- Bad: two technical rounds can carry a change the maintainer never hears about; the limit of
  two bounds it.
- Bad: one more record line and more rules in `check_review_record.py`, `review_summary.py` and
  the skills.
- Neutral: records written before this ADR have no `Kind:` line, so their counts and results
  are unchanged.

### Confirmation
- `scripts/tests/test_check_review_record.py`: a clean merge passes; a resolved conflict, an
  edit in a merge and the lean path fail; a technical round 4 without escalation passes; a third
  technical round needs `Escalated:`; a technical round after a blocked round or as round 1
  fails; a `base merge` round with an own commit fails; review rounds are counted apart.
- `scripts/tests/test_review_summary.py` shows the kind; `scripts/tests/test_factory_status.py`
  covers `covers_head` after an edited merge.
- Evals of `af-code-review`: plan drift graded P3 and behaviour outside the spec P1; a CI fix
  after a passing round recorded as a technical round.
- CR-010 and FR-43 (replacing FR-30) state the grading, the merge rule and technical rounds.

## Pros and Cons of the Options

### 1. Behaviour P1 / drift P3, resolved merges only, two technical rounds before an escalation
- Good: each rule is checkable offline; the maintainer is asked about long reviews and about a
  third technical round.
- Bad: the line between a CI fix and a change is the reviewer's judgement.

### 2. Plan drift P2
- Good: drift is tracked in the deferred issue.
- Bad: every pull request with a forgotten file in the plan fills that issue.

### 3. Every base merge needs a round
- Good: simplest rule.
- Bad: the merge train updates branches; every update would need a review of nothing.

### 4. Technical rounds without a limit
- Good: never asks the maintainer about CI.
- Bad: a large change presented as a CI fix would pass without his knowledge.

### 5. No change
- Good: no work.
- Bad: resolved merges stay unreviewed; the maintainer keeps escalating rounds caused by CI.

## More Information
- Refines ADR-0041 and ADR-0056; supersedes neither. Cites ADR-0010, ADR-0019, ADR-0030, FR-30; CR-010 and FR-43.
- Merged as `proposed` in #349 and accepted by the maintainer on 2026-12-08 (#351).
- Issues #345 (this decision), #203 (Part 3), #98 (the evidence).
