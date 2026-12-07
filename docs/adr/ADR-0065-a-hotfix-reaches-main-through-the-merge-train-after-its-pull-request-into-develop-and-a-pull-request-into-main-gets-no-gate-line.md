---
status: proposed
date: 2026-12-07
decision-date:
deciders: Adam Dąbkowski
supersedes:
superseded-by:
---
# ADR-0065 A hotfix reaches main through the merge train after its pull request into develop, and a pull request into main gets no gate line

## Context and Problem Statement
ADR-0006 sends a hotfix from `main` through two pull requests from one branch, first into
`develop`, then into `main`; ADR-0034 keeps that route for defects the maintainer wants in
production. Nothing can carry the second pull request: the merge train, the only merge path
(ADR-0002), refuses every pull request into `main` that is not the release `develop → main`
(`scripts/merge-pr.sh`, step 1). The skills disagree: `af-pr` and the router say one pull
request into `main`, `af-triage` and `af-factory` say two (PoC-readiness review 2026-12-02,
finding B-4; #203).

The order of ADR-0006 also meets GR-GIT-005: the first pull request merges only when its head
contains the tip of `develop`, so after it the `hotfix/` branch carries `develop`'s commits. A
second pull request from that branch as it is would squash all of `develop` into `main`.

Since #217 the review comment of a pull request into `main` has no gate line (the maintainer's
choice; `scripts/ci/review_summary.py`, `docs/tech.md`), while ADR-0041 ("Review comment")
says every comment carries the result of `Review record`; and the comment calls a hotfix's
second pull request a release (#231, R2-1 and R2-2).

How does a hotfix's second pull request reach `main`, and what does the review comment of a
pull request into `main` say?

## Decision Drivers
- ADR-0006's order stays: the fix is reviewed and lands in `develop` first (maintainer,
  feature grilling of #203, 2026-12-07).
- Every merge into `develop` or `main` goes through the merge train (ADR-0002).
- GR-GIT-005 (a head contains its base's tip) stays a MUST without exceptions.
- `main` receives only the hotfix's change, never unreleased work of `develop`.
- The review comment does not claim a gate that did not run, and names what the pull request is.

## Considered Options
1. `develop` first; the second pull request from `hotfix/<N>-<slug>` re-created on `main` with
   the hotfix's own commits, merged with `scripts/merge-pr.sh --hotfix`.
2. `develop` first; the second pull request from the same branch as it is.
3. `main` first, then a back-merge or a second pull request into `develop`.
4. `develop` first; hotfix heads exempt from GR-GIT-005, so the branch never takes `develop`.

## Decision Outcome
Chosen option: "1", because it keeps ADR-0006's order and GR-GIT-005 and is the only option in
which `main` receives exactly the hotfix.

- **Route.** A `hotfix/<N>-<slug>` branch from `main` takes the full path into `develop` (spec,
  review record, merge train, squash). Then the branch is re-created from the tip of `main`
  with the hotfix's own commits (the non-merge commits of the merged pull request that neither
  `develop` nor `main` contains; GitHub deletes the merged head branch, so the name is free) and
  a second pull request into `main` is opened, titled `fix: #<N> …` (no new commit type;
  `hotfix:` stays invalid, GR-GIT-001).
- **Train.** `scripts/merge-pr.sh <pr> --hotfix` merges only a pull request with head
  `hotfix/<N>-<slug>`, base `main`, a `fix` title with the branch's issue, at least one merged
  pull request from the same head branch into `develop`, and no commit of `develop` that
  `main` lacks in its head; it squashes, as into `develop`. `--hotfix` and `--release` exclude
  each other; any other pull request into `main` is refused.
- **Checks of the second pull request.** `Spec artefacts` and `Review record` skip it (target
  `main`): its change passed both in the pull request into `develop`. `Catalogue`, `Commit
  messages`, `Issue type` and the rest run.
- **Review comment of a pull request into `main`.** It has one line and the footer, and no
  gate line: a release says "Release pull request into main …", a `hotfix/` head says "Hotfix
  pull request into main …"; both say the change was reviewed in its pull request into
  `develop`. This replaces, in ADR-0041 "Review comment", the item "the result of `Review
  record`" for pull requests into `main`; the rest of ADR-0041 stands.

### Consequences
- Good: a hotfix reaches production through the train, and the train proves the order: no
  `--hotfix` merge without the merged pull request into `develop`.
- Good: `main` gets only the hotfix; the train refuses a head that carries `develop`.
- Good: the review comment says what each pull request into `main` is, and ADR-0041's text no
  longer contradicts the comment.
- Bad: the second pull request needs a re-created branch and a cherry-pick; a conflict with
  `main` is resolved on that branch by hand. `af-pr` carries the steps.
- Bad: the hotfix lands in `develop` and `main` as two different squash commits; the next
  release merge sees the same change on both sides (expected clean).
- Bad (known limit): a second hotfix before the next release sees the first hotfix's files
  against an older merge base in its pull request into `develop`; to be confirmed at the first
  real case and decided then.

### Confirmation
- `scripts/tests/test_merge_pr_hotfix.sh`: the train's `--hotfix` rules and refusals.
- `scripts/tests/test_review_summary.py`: the hotfix and release lines, no gate line.
- `scripts/tests/test_factory_status.py`: the router leads to the second pull request.
- ADR-0006's confirmation at the first real hotfix: after the next release
  `git log main..develop` does not contain the hotfix.

## Pros and Cons of the Options

### 1. Re-created branch and `--hotfix` (chosen)
- Good: ADR-0006's order, GR-GIT-005 and the train all hold; `main` gets only the hotfix.
- Bad: the branch is re-created; the hotfix exists as two commits.

### 2. The same branch as it is
- Good: no re-creation; literally "one branch, two pull requests".
- Bad: after GR-GIT-005 the branch contains `develop`; the squash into `main` would release
  unreleased work.

### 3. `main` first, then `develop`
- Good: one branch, no `develop` commits in it; production gets the fix sooner.
- Bad: changes ADR-0006's order; the change reaches production before it is reviewed in
  `develop`'s full path. Rejected by the maintainer.

### 4. Exempt hotfix heads from GR-GIT-005
- Good: one branch, no re-creation.
- Bad: the pull request into `develop` would merge on checks of an old `develop`; it weakens a
  MUST guardrail for one branch type.

## More Information
- Replaces in ADR-0041 ("Review comment") only the gate item for pull requests into `main`;
  does not supersede ADR-0041.
- Refines ADR-0006 (how the hotfix's second pull request is made and merged; its order and
  the rest stand) and ADR-0002 (the train merges into `main` a release or a hotfix); does not
  supersede them.
- Related: ADR-0019, ADR-0034, ADR-0040, ADR-0064; GR-GIT-001, GR-GIT-003, GR-GIT-005;
  #203 (T-11 Part 1), #217, #231; `specs/203-process-rules/`.
