---
status: accepted
date: 2026-12-07
decision-date: 2026-12-07
deciders: Adam Dąbkowski
supersedes:
superseded-by:
refines: ADR-0002, ADR-0006
---
# ADR-0065 A hotfix reaches main through the merge train after its pull request into develop, and a pull request into main gets no gate line

## Context and Problem Statement
ADR-0006 sends a hotfix from `main` through two pull requests from one branch, first into
`develop`, then into `main`; ADR-0034 keeps that route for defects the maintainer wants in
production. Nothing can carry the pull request into `main`: the merge train, the only merge
path (ADR-0002), refuses every pull request into `main` that is not the release
`develop → main` (`scripts/merge-pr.sh`, step 1). The skills disagree: `af-pr` and the router
say one pull request into `main`, `af-triage` and `af-factory` say two (PoC-readiness review
2026-12-02, finding B-4; #203).

ADR-0006's single branch also meets GR-GIT-005: the pull request into `develop` merges only
when its head contains the tip of `develop`, so after it the `hotfix/` branch carries
`develop`'s commits, and a pull request from it into `main` would squash all of `develop` into
`main`.

Since #217 the review comment of a pull request into `main` has no gate line (the maintainer's
choice; `scripts/ci/review_summary.py`, `docs/tech.md`), while ADR-0041 ("Review comment")
says every comment carries the result of `Review record`; and the comment calls a hotfix's
pull request into `main` a release (#231, R2-1 and R2-2).

How does a hotfix reach `develop` and `main`, and what does the review comment of a pull
request into `main` say?

## Decision Drivers
- ADR-0006's order stays: the change lands in `develop` first (maintainer, feature grilling of
  #203, 2026-12-07).
- Every merge into `develop` or `main` goes through the merge train (ADR-0002).
- GR-GIT-005 (a head contains its base's tip) stays a MUST without exceptions.
- `main` receives only the hotfix's change, never unreleased work of `develop`.
- No history is rewritten; the review record's round SHAs stay on the branch they review.
- The review comment does not claim a gate that did not run, and names what the pull request is.

## Considered Options
1. Two branches: `hotfix/<N>-<slug>` into `main` through `merge-pr.sh --hotfix`, and
   `fix/<N>-<slug>` (the hotfix branch plus a merge of `develop`) into `develop` first.
2. One branch as it is: the second pull request from the same `hotfix/` branch.
3. One branch, re-created on `main` with cherry-picks of the hotfix's commits after the merge
   into `develop`.
4. `main` first, then a back-merge or a second pull request into `develop`.
5. One branch; hotfix heads exempt from GR-GIT-005, so it never takes `develop`.

## Decision Outcome
Chosen option: "1", because it keeps ADR-0006's order, GR-GIT-005 and the train, rewrites no
history, and gives `main` exactly the hotfix (maintainer, 2026-12-07).

- **Hotfix branch.** `hotfix/<N>-<slug>` from `main` holds the work, the spec directory, the
  review record and every review round. It never merges `develop`; the train updates it only
  with `main`.
- **Develop branch.** `fix/<N>-<slug>` is the hotfix branch plus a merge of `develop`
  (conflicts are resolved in that merge commit). Its pull request into `develop`, titled
  `fix: #<N> …`, meets GR-GIT-005, carries the hotfix's spec directory and record (a merge
  commit after the last round needs no round, ADR-0041) and merges first, through the normal
  train (squash).
- **Into `main`.** Then the pull request from `hotfix/<N>-<slug>` into `main`, titled
  `fix: #<N> …` (no new commit type; `hotfix:` stays invalid, GR-GIT-001), merges with
  `scripts/merge-pr.sh <pr> --hotfix`, which requires head `hotfix/<N>-<slug>`, base `main`, a
  `fix` title with the branch's issue, a merged pull request into `develop` for the same issue
  N (any head), and no commit of `develop` that `main` lacks in its head; it squashes.
  `--hotfix` and `--release` exclude each other; any other pull request into `main` is refused.
  `Spec artefacts` and `Review record` skip it (target `main`); `Catalogue`, `Commit messages`,
  `Issue type` and the rest run.
- **Review comment of a pull request into `main`.** It has one line and the footer, and no
  gate line: a release says "Release pull request into main …", a `hotfix/` head says "Hotfix
  pull request into main …"; both say the change was reviewed in its pull request into
  `develop`. This replaces, in ADR-0041 "Review comment", the item "the result of `Review
  record`" for pull requests into `main`; the rest of ADR-0041 stands.

### Consequences
- Good: a hotfix reaches production through the train, and the train proves the order: no
  `--hotfix` merge without the merged pull request into `develop` for the issue.
- Good: `main` gets only the hotfix; the train refuses a hotfix head that carries `develop`.
- Good: no rewritten history and no dependence on the "delete branch on merge" setting; the
  record's SHAs stay reachable from both branches.
- Good: a second hotfix before the next release merges a `develop` that already has the first,
  so its pull request into `develop` shows only its own change.
- Good: the review comment says what each pull request into `main` is, and ADR-0041's text no
  longer contradicts the comment.
- Bad: two branches and two pull requests per hotfix; `af-pr` and the router carry the steps.
- Bad: the hotfix lands in `develop` and `main` as two different squash commits; the next
  release merge sees the same change on both sides (expected clean).

### Confirmation
- `scripts/tests/test_merge_pr_hotfix.sh`: the train's `--hotfix` rules and refusals.
- `scripts/tests/test_factory_status.py` and `test_check_review_record.py`: the router's two
  hotfix steps; the `fix/` branch passes `Review record` without a new round.
- `scripts/tests/test_review_summary.py`: the hotfix and release lines, no gate line.
- ADR-0006's confirmation at the first real hotfix: after the next release
  `git log main..develop` does not contain the hotfix.

## Pros and Cons of the Options

### 1. Two branches (chosen)
- Good: ADR-0006's order, GR-GIT-005 and the train hold; `main` gets only the hotfix; no
  history rewritten.
- Bad: one more branch and the merge of `develop` into it.

### 2. One branch as it is
- Good: literally "one branch, two pull requests".
- Bad: after GR-GIT-005 the branch contains `develop`; the squash into `main` would release
  unreleased work.

### 3. One branch, re-created with cherry-picks
- Good: one branch name; `main` gets only the hotfix.
- Bad: rewrites history: the cherry-picked commits are new, so the review record's round SHAs
  are no longer on the branch that reaches `main`; it depends on "delete branch on merge" (or a
  force push) to reuse the name.

### 4. `main` first, then `develop`
- Good: one branch, no `develop` commits in it; production gets the fix sooner.
- Bad: changes ADR-0006's order; the change reaches production before it lands in `develop`.

### 5. Exempt hotfix heads from GR-GIT-005
- Good: one branch, nothing re-created.
- Bad: the pull request into `develop` would merge on checks of an old `develop`; it weakens a
  MUST guardrail for one branch type.

## More Information
- Replaces in ADR-0041 ("Review comment") only the gate item for pull requests into `main`;
  does not supersede ADR-0041.
- Refines ADR-0006 (a hotfix uses two branches, `hotfix/` and `fix/`, for its two pull
  requests; the order and the rest stand) and ADR-0002 (the train merges into `main` a release
  or a hotfix); does not supersede them.
- Related: ADR-0019, ADR-0034, ADR-0040, ADR-0064; GR-GIT-001, GR-GIT-003, GR-GIT-005;
  #203 (T-11 Part 1), #217, #231; `specs/203-process-rules/`.
