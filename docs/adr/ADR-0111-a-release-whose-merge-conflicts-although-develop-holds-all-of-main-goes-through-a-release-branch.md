---
status: accepted
date: 2026-12-11
decision-date: 2026-12-11
deciders: Adam Dąbkowski
supersedes:
superseded-by:
refines: ADR-0060, ADR-0066, ADR-0085
---
# ADR-0111 A release whose merge conflicts although develop holds all of main goes through a release branch

## Context and Problem Statement
ADR-0066 merges the release pull request `develop → main` when merging `main` into `develop`
gives `develop`'s tree, and otherwise refuses and sends the change through a squashed back-merge
into `develop`. ADR-0085 releases a patch from `main` after a hotfix (ADR-0065) and expects the
next release to merge without a back-merge.

After the patch `v0.3.5` (#447, `b2097606` on `main`) `develop` held the hotfix's twin
`a5724c90`, and later pull requests changed the same lines again (#484, #490). Both twins add and
remove exactly the same lines (the same `git patch-id`), and `develop` holds all of `main`, but a
three-way merge from the old merge base (`8554522d`, `v0.3.4`) sees two edits of one region and
conflicts in six files. The release pull request #633 was refused (GR-GIT-005). The back-merge of
ADR-0066 cannot help: its merged tree is `develop`'s tree, so its squash changes nothing on
`develop` and the merge base stays (#634). A merge commit on `develop` is excluded by ADR-0066
and the `develop` ruleset (squash only, ADR-0089), and GitHub refuses to merge a pull request
that conflicts. `v0.4.0` was therefore released by the maintainer's override from a branch
`develop` + a merge of `main` (#636, merged as `5fd8b3ec`), a path outside ADR-0002, ADR-0060 and
ADR-0066 that `scripts/merge-pr.sh` could not run (#635).

How does the next release go through the merge train when `main` holds a hotfix whose twin
`develop` later changed again?

## Decision Drivers
- The next hotfix-then-release case runs through the merge train without an override (#635, P1).
- GR-GIT-004 and GR-GIT-005 stay whole; no merge commit on `develop`; the `develop` ruleset stays
  squash only (ADR-0002, ADR-0066, ADR-0089).
- A change on `main` that `develop` lacks is never dropped silently (ADR-0066).
- The tree that lands on `main` is `develop`'s tree, whose checks ran (ADR-0066).
- The usual release and the products' releases stay as they are.
- One check decides for the train and for CI `Base is current` (ADR-0066).

## Considered Options
1. A release branch `chore/<R>-release-vX.Y.Z`: `develop`'s tip plus one merge of `main` with
   `develop`'s tree, accepted by the train and CI on a provenance proof, only when the usual
   release is refused.
2. A merge commit into `develop`: a back-merge pull request `main → develop` merged with a merge
   commit (ADR-0066 option 2).
3. Prevent the divergence: forbid `develop` to change a released hotfix's lines until the next
   release, or give up patches from `main` (ADR-0085).
4. Releases as tags only, with maintenance branches for patches and no `main` (ADR-0066 option 4).
5. The release branch for every release, not only when the usual release is refused.

## Decision Outcome
Chosen option: "1", because it is the best long-term way within the current model: it handles
every later case of a hotfix whose lines `develop` changed again, keeps `develop` squash only and
needs no ruleset change, and is additive for products (the maintainer, feature grilling of #635,
2026-12-11).

| Element | Decision |
|---|---|
| Provenance proof | L is the last merge commit on `main`'s first-parent line. The proof holds when merging L into `develop` gives `develop`'s tree (ADR-0066's rule at L) and every commit after L on that line has one parent and the subject `fix[(scope)][!]: #N … (#PR)` of a hotfix squash (ADR-0065), with a twin on `develop`: the last commit of `L..develop`, no merges, titled `fix[(scope)][!]: #N ` and committed no later than the hotfix (ADR-0085's rule, `fix!:` included), not taken by another hotfix. Equal `git patch-id --stable` is reported as extra evidence; twins that differ pass, since the `fix/` pull request into `develop` reviewed the difference. Git only, no GitHub call. |
| The usual release | unchanged: the train merges `develop → main` when the merge gives `develop`'s tree (ADR-0066) |
| Refusal of `develop → main` | when the proof holds, it names the release branch (`scripts/release.py release-branch --issue <R> --version <X.Y.Z>` in core, `git merge -s ours` elsewhere) instead of the back-merge; without the proof, the back-merge of ADR-0066 as before |
| Release branch | `chore/<R>-release-vX.Y.Z` (the release-prep branch's name, deleted when that pull request merged; GR-GIT-001 unchanged) into `main`, titled `chore(release): #R vX.Y.Z`; `develop`'s tip plus one merge commit of `main`'s tip whose tree is `develop`'s tree, subject `chore: #R merge main into the release vX.Y.Z` |
| `release.py release-branch` | creates it locally with `git commit-tree`, only when `develop` has the section `[X.Y.Z]` and its release-prep commit, neither the tag nor the branch exists, the usual way does not apply and the proof holds; prints the proof and the next steps; pushes nothing |
| Base check | `scripts/ci/check_base_is_current.py`, for the train and CI: a release branch into `main` passes only when it contains `main`'s and `develop`'s tips (`--develop`, default `origin/develop`), its tree is `develop`'s tree and the proof holds |
| Merge train | `merge-pr.sh --release` takes head `develop` or the release branch whose title names its issue and version; it checks the release branch every round, never updates it, starts a new round when `main`, `develop` or the head moved, and merges it with a merge commit `chore(release): #R vX.Y.Z (#PR)` |
| Tag | `release.py publish` tags that merge commit as any release (ADR-0060); GitHub's default merge subject is accepted from head `develop` or the release branch of that version |
| After it | `main` contains `develop`'s tip; the next release from `develop` is the usual way again |

### Consequences
- Good: the hotfix-then-release case of `v0.4.0` runs through the train, CI and `publish` without an override; the refusal names the one command to run.
- Good: `develop` stays squash only, GR-GIT-004 and GR-GIT-005 need no new exception (the release branch contains `main` by ancestry), and the tree on `main` is `develop`'s tree.
- Good: a `main` change that `develop` lacks still stops the release and names the back-merge.
- Good: additive for products: the managed check and train accept the same branch, which a product creates with `git merge -s ours`.
- Bad: one more branch and pull request in the rare case; the release pull request from `develop` is closed unmerged.
- Bad: the twin is found by issue number and commit time, not content (as in ADR-0085); a twin committed after its hotfix gives no proof and sends the release to the back-merge.
- Bad: the branch goes stale when `develop` or `main` moves; it is created again.
- Bad: the release branch reuses the release-prep branch's name, so a release-prep branch left behind must be deleted first.

### Confirmation
- `scripts/tests/test_check_base_is_current.py`: the proof (twins equal and different, `fix!:`, no twin, a late twin, a commit that is not a hotfix, no merge commit), the refusal naming the release branch, a passing, stale, foreign-tree and proof-less release branch, CI's default `origin/develop`, and the next release from `develop` as the usual way.
- `scripts/tests/test_release.py`: `release-branch` creates the branch and pushes nothing, and its refusals; `publish` accepts GitHub's default subject from the release branch.
- `scripts/tests/test_merge_pr_release.sh` (CI `Shell scripts`): the refusal with the filled command, the merge of the release branch, and its refusals.
- The real history: the check refuses `develop` `7d9e4a47` against `main` `b2097606` with the release branch named and passes #636's head `72f1e414` with `b2097606 ↔ a5724c90: the same patch`.

## Pros and Cons of the Options

### 1. A release branch, only when the usual release is refused (chosen)
- Good: no change to `develop`'s rules or the ruleset; the train, CI and `publish` run it.
- Good: proven by `v0.4.0`'s path, now with a check instead of an override.
- Bad: a second head shape for the release pull request and one more command in the runbook.

### 2. A merge commit into `develop`
- Good: `develop`'s history contains `main`, as in classic git-flow, and the merge base moves.
- Bad: GitHub cannot limit merge methods by head, so the `develop` ruleset would allow merge commits for every pull request, in products too (ADR-0089); it reverses ADR-0066's rejection of its option 2 and needs exemptions in the process checks.

### 3. Prevent the divergence
- Good: no new path.
- Bad: with squash-only `develop` the twin never shares history with the hotfix, so any later change of its lines recreates the conflict; forbidding such changes blocks real work (#484, #490), and giving up patches from `main` reverses ADR-0085.

### 4. Releases as tags only, with maintenance branches
- Good: removes the class of #290 and #635: nothing merges back into a single line.
- Bad: changes ADR-0002, ADR-0006, ADR-0060, ADR-0065, ADR-0066, ADR-0085 and the model products inherit; a separate decision for an epic, not a fix before the next release.

### 5. The release branch for every release
- Good: one release path; the release pull request's head always contains `main`, so ADR-0066's exception and GitHub's "behind" display go away in core.
- Bad: one more branch, command and push in every release; products keep releasing from `develop`, so the train keeps both heads anyway (the maintainer chose "only when needed").

## More Information
- Refines ADR-0060 (a release pull request may come from a release branch), ADR-0066 (a conflicting merge with the provenance proof is released through a release branch, not refused toward the back-merge) and ADR-0085 (the next release after a patch whose lines `develop` changed again); does not supersede them.
- CR-028 amends FR-32; NFR-03 and GR-GIT-005 are unchanged.
- Related: ADR-0002, ADR-0065, ADR-0089; GR-GIT-001, GR-GIT-004, GR-GIT-005; #447, #484, #490, #633, #634, #635, #636; `docs/runbooks/release.md` ("Release branch"); spec `specs/635-release-branch-after-hotfix/`.
