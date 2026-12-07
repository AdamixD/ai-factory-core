---
status: accepted
date: 2026-12-07
decision-date: 2026-12-07
deciders: Adam Dąbkowski
supersedes:
superseded-by:
---
# ADR-0066 The release merge train never updates develop and merges when main adds nothing develop lacks

## Context and Problem Statement
Pull requests into `develop` are squashed and the release `develop → main` is a merge commit
(ADR-0002), so after every release `main` holds a commit that `develop` never gets: the
release merge commit. The next release pull request therefore shows `develop` behind `main`,
and `scripts/merge-pr.sh --release` updated it with `gh pr update-branch` (ADR-0003 kept the
server-side update for the release because a local update would push `develop`). The
server-side update pushes the same thing: on `v0.2.0` (2026-12-07, PR #289) it pushed
c642478 "Merge branch 'main' into develop" straight to `develop`, `Through a pull request`
(GR-GIT-004) rejected it, `develop` turned red and the train refused every merge. The release
merged by hand with the maintainer's yes (#290).

## Decision Drivers
- GR-GIT-004 stays whole: only a merged pull request moves `develop` or `main`.
- GR-GIT-005 keeps its purpose: the tree whose checks ran is the tree that lands.
- Squash into `develop` stays (ADR-0002); no merge commits on `develop`.
- No extra pull request after every release.
- A change on `main` that `develop` lacks must never be dropped silently.

## Considered Options
1. Never update `develop` in the release train; merge when `main` adds nothing `develop` lacks.
2. A back-merge pull request `main → develop` after every release, merged with a merge commit.
3. A GR-GIT-004 exception for a merge commit whose parents are the previous `develop` head and
   a `main` commit.
4. Releases as tags only, without a `main` branch.

## Decision Outcome
Chosen option: "1", because the commits that put `main` ahead after a release are its own
release merge commits (and hotfixes that reach `develop` first, ADR-0065): their content is
already on `develop`, so the release merges without touching `develop`, with no rule exception
and no extra pull request.

| Element | Decision |
|---|---|
| Branch update (release `develop → main`) | none; replaces the row "Branch update (release `develop → main`)" of ADR-0003, whose other rows stay |
| GR-GIT-005 | restated (`policies/git/POLICY.md` 0.1.3): the release pull request `develop → main` may hold the base tip's content instead of its commit, when merging the base tip into the head gives the head's tree; every other pull request still contains the base tip |
| One check | `scripts/ci/check_base_is_current.py` decides for the train and for CI `Base is current` of core and of products (managed copy); its failure on the release pull request never suggests "Update branch" |
| `main` ahead of `develop` | the train fetches both and merges them locally (`git merge-tree --write-tree develop main`); the result is `develop`'s tree → it logs "merging without an update" and merges the release pull request as it is (merge commit, `--match-head-commit`) |
| `main` adds content or the merge conflicts | refuse (exit 1), nothing merged; the back-merge is an ordinary pull request into `develop`: `fix/<N>-<slug>` from `develop` that merges `main`, squashed through the train; then rerun `--release` |
| GitHub's "Update branch" and `gh pr update-branch` | never used on the release pull request (`docs/runbooks/release.md`) |

### Consequences
- Good, because `develop` stays green after a release and the train needs no exception.
- Good, because a `main`-only change stops the release with the way out named.
- Bad, because `develop`'s history never contains `main`'s merge commits; GitHub keeps
  showing the release pull request as behind `main` (cosmetic).
- Bad, because GR-GIT-005 gets an exception for one pair of branches; it holds because the
  merged tree equals the checked head's tree, which is what the rule protects.
- Bad, because the train needs a clone with a remote that points at the repository for
  `--release` too (it already did for every other mode).

### Confirmation
`scripts/tests/test_merge_pr_release.sh` (CI `Shell scripts`): a release merge commit ahead
merges without `gh pr update-branch`; content ahead refuses and merges nothing.
`scripts/tests/test_check_base_is_current.py`: the exception holds only for `develop → main`
and only when `main` adds nothing.

## Pros and Cons of the Options

### 1. No update, content check (chosen)
- Good, because no rule, merge method or process check changes.
- Bad, because it relies on `git merge-tree` (git 2.38 or later) in the maintainer's clone.

### 2. Back-merge pull request after every release
- Good, because `develop`'s history contains `main`.
- Bad, because it needs a merge commit into `develop` (against ADR-0002's squash) and
  exemptions in the process checks for a head that is not a work branch, and one more pull
  request per release.

### 4. Releases as tags without `main`
- Good, because products sync only from annotated tags (ADR-0021): the class of #290 disappears.
- Bad, because it changes ADR-0002, ADR-0006, ADR-0060, ADR-0065 and the model products inherit;
  a separate decision, not a bug fix.

### 3. GR-GIT-004 exception
- Good, because it is the least code.
- Bad, because it weakens "only through a pull request" for any merge of `main` pushed to
  `develop`.

## More Information
- Overrides, for the release pull request only: ADR-0065's driver "GR-GIT-005 … stays a MUST
  without exceptions" and ADR-0002's "a pull request with a stale base has a red `Base is
  current` check"; both still hold for every other pull request. NFR-03 changes by CR-008.
- Issue #290; release `v0.2.0`, PR #289; ADR-0002, ADR-0003 (its release update row), ADR-0021,
  ADR-0065; GR-GIT-004, GR-GIT-005.
- Decided with the maintainer at grilling on 2026-12-07 (option 1); after the review found the
  conflict with GR-GIT-005, the maintainer kept option 1 with the restated rule.
