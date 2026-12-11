# Implementation Plan: A release branch when main holds a hotfix that develop later extended

**Branch**: `fix/635-release-branch-after-hotfix` | **Date**: 2026-12-11 | **Spec**: [spec.md](spec.md)
**Input**: Feature specification from `specs/635-release-branch-after-hotfix/spec.md`

## Summary

One check, `scripts/ci/check_base_is_current.py`, gains the provenance proof (L, the last merge
commit on `main`'s first-parent line, adds nothing `develop` lacks, and every hotfix squash after L
has its `fix: #N` twin on `develop`) and a second release head: a pull request
`chore/<R>-release-vX.Y.Z → main` passes only when the head contains `main`'s and `develop`'s tips,
its tree is `develop`'s tip's tree and the proof holds. On the release pull request from `develop`
its refusal names `release.py release-branch` when the proof holds. `scripts/release.py` gets the
subcommand `release-branch`, which creates that branch locally with `git commit-tree` (develop's
tree, parents develop and main), and `publish` accepts GitHub's default merge subject from the
release branch. `scripts/merge-pr.sh --release` accepts the release branch head, checks it in every
round against the fetched tips of `main` and `develop`, never updates it, and merges it with a merge
commit. ADR-0111 (proposed) refines ADR-0060, ADR-0066 and ADR-0085; CR-028 (proposed) amends FR-32;
the runbook, `docs/tech.md`, `docs/runbooks/merge-train.md` and the `af-merge` skill name the path.

## Technical Context

**Language/Version**: Python 3 (standard library only: `check_base_is_current.py` is a managed copy
that products run with plain `python3`; `release.py` likewise); Bash for `merge-pr.sh`.
**Primary Dependencies**: git 2.38 or later (`git merge-tree --write-tree`, already required by
ADR-0066), `git patch-id --stable`, `git commit-tree`; `gh` only where it is used today.
**Storage**: none; the repository and GitHub.
**Testing**: `scripts/tests/test_check_base_is_current.py` (throwaway repositories),
`scripts/tests/test_release.py` (bare remote and fake `gh`), `scripts/tests/test_merge_pr_release.sh`
(fake `gh`, local clone); CI `Shell scripts` and the unittest discovery run them.
**Target Platform**: the maintainer's clone (macOS, Linux) and GitHub Actions `ubuntu-latest`
(`fetch-depth: 0`, so `origin/develop` exists in CI `Base is current`).
**Project Type**: maintainer tools and a CI check of core, managed into products.
**Performance Goals**: one `git merge-tree` and one `git log` per check; a patch-id per hotfix.
**Constraints**: every existing answer of the check, the train and `release.py` stays (SC-003); the
CI workflow lines stay unchanged (products' managed `ci.yml` too): the check finds `develop`'s tip
itself (`--develop`, default `origin/develop`); no ruleset or policy change.
**Scale/Scope**: a release after a patch holds a handful of hotfixes since L.

## Constitution Check

- I. Spec-driven: issue #635, branch `fix/635-release-branch-after-hotfix`, spec, plan, tasks;
  every step invoked as its skill – pass.
- II. `docs/` living state: `docs/runbooks/release.md`, `docs/runbooks/merge-train.md`,
  `docs/tech.md`, ADR-0111 and its README row and CR-028 in the same pull request; FR-32's text follows
  CR-028's acceptance – pass.
- III. Stable identifiers: ADR-0111 and CR-028 come from the coordinator (`scripts/next_id.py`,
  ADR-0069); FR-32 is amended in place when CR-028 is accepted (as CR-025 and CR-026 amended FR-37) – pass.
- IV. No fork of Spec Kit: untouched – pass.
- V. One source, two agents: `skills/af-merge/SKILL.md` changes and the generated copies come from
  `factory_sync.py` – pass.
- VI. Guardrails are checks: GR-GIT-005 keeps its check, now with the release branch case; the
  refusals are tested; `MUST coverage` unchanged (same check, same rule ID) – pass.
- VII. Decisions recorded: ADR-0111, `proposed`; the maintainer sets its status – pass.
- VIII. English: repository text in English; the maintainer's words quoted verbatim – pass.
- Branching and Delivery: "Releases merge `develop` into `main` with a merge commit and a tag" holds –
  the release branch carries `develop`'s tip and its tree; no amendment needed.

Re-check after design: unchanged – pass.

## Research (Phase 0)

- **R1 Why a branch at all.** GitHub refuses to merge a pull request that conflicts, and the
  ruleset of `develop` allows only squash, so a squash cannot record `main` in `develop`'s history
  (#634). The resolution commit must live on the head of the pull request into `main`. Decision:
  the release branch (maintainer, grilling). Alternatives (c) merge commit into `develop`,
  (b) prevention, (d) tags-only: rejected in the spec's Clarifications.
- **R2 The proof works on the real history.** `git merge-tree --write-tree origin/develop 7fe029cf`
  (L, the v0.3.4 release merge) gives `develop`'s tree; `b2097606` and `a5724c90` have the same
  `git patch-id --stable`; `git cherry origin/develop origin/main` marks `b2097606` `-`. Decision:
  L by `git rev-list --first-parent --parents <main>` up to the first commit with two parents; the
  hotfix subject is release.py's `HOTFIX_SUBJECT`; the twin is release.py's ADR-0085 rule (last
  `develop` commit of `L..develop`, no merges, `fix[(scope)][!]: #N `, committer time no later than
  the hotfix's), generalised to accept `fix!:` on both sides.
- **R3 One implementation.** `check_base_is_current.py` is stand-alone (managed copy, standard
  library) and cannot import `release.py`. Decision: the proof lives in `check_base_is_current.py`
  (`provenance()`); `release.py` already puts `scripts/ci` on `sys.path` and imports it. The patterns
  stay in sync by a test that compares `release.HOTFIX_SUBJECT` with the check's pattern. The release
  branch pattern copies `process_rules.RELEASE_BRANCH` with a comment, as `merge-pr.sh` does for the
  sync branch.
- **R4 Where `develop`'s tip comes from.** CI checks out the head with `fetch-depth: 0`, so
  `refs/remotes/origin/develop` is present; the train fetches `<remote>/develop`. Decision: an
  optional `--develop SHA`, default `origin/develop`; when it cannot be resolved, exit 2 for the
  release branch case only.
- **R5 Creating the branch without touching the working tree.** `git commit-tree <develop>^{tree}
  -p <develop> -p <main>` writes exactly the merge with `develop`'s tree; `git branch <name> <sha>`
  names it. No checkout, no conflict markers, nothing pushed. Its message:
  `chore: #R merge main into the release vX.Y.Z` plus the proof lines. A `chore:` subject with the
  branch's issue passes `Commit messages` on a `chore/` head (as `72f1e414` did on #636).
- **R6 Stale branch.** If `develop` moves, the head's tree no longer equals `develop`'s tip (a new
  squash always changes the tree) – refuse "recreate the branch". If `main` moves, the head no
  longer contains `main` – refuse; the train never updates a release branch. The train re-reads
  `develop`'s tip after waiting for checks and starts a new round when it moved.
- **R7 Products.** The managed `check_base_is_current.py` and `merge-pr.sh` reach products with the
  next sync; a product that never creates a release branch sees no change (additive). `release.py`
  is core only.

## Design (Phase 1)

### Data model

| Entity | Definition | Rules |
|---|---|---|
| Release branch | head `chore/<R>-release-vX.Y.Z`, base `main` | contains `main`'s and `develop`'s tips; tree = `develop`'s tip's tree; title `chore(release): #R vX.Y.Z` (train) |
| L | first commit with two parents on `main`'s first-parent line | merging L into `develop` gives `develop`'s tree |
| Hotfix | a commit after L on that line | one parent; subject `fix[(scope)][!]: #N … (#PR)` |
| Twin | last commit of `L..develop` (no merges) `fix[(scope)][!]: #N ` with committer time ≤ the hotfix's, not taken by another hotfix | exists for every hotfix; patch-id equality reported |
| Proof | `provenance(develop, main)` | holds when L exists, L adds nothing, and every hotfix has a twin |

### Contracts

`scripts/ci/check_base_is_current.py --base-ref NAME --head-ref NAME --base SHA --head SHA [--pr N]
[--develop REV]`

| Case | Exit | Message |
|---|---|---|
| base `main`, head `chore/<R>-release-vX.Y.Z`: head contains `main` and `develop`, tree = `develop`'s, proof holds | 0 | names the proof (each hotfix, its twin, equal or different patches) |
| same, head lacks `main`'s tip | 1 | `main` moved: recreate the branch with `release.py release-branch` |
| same, head lacks `develop`'s tip or its tree differs | 1 | `develop` moved or the branch holds other content: recreate it |
| same, proof fails | 1 | names the cause and the back-merge through a pull request into `develop` |
| same, `--develop` unresolvable | 2 | git error |
| `develop → main`, contains or merge gives `develop`'s tree | 0 | unchanged |
| `develop → main`, otherwise, proof holds | 1 | names `scripts/release.py release-branch --issue <R> --version <X.Y.Z>` and the runbook; never "Update branch" |
| `develop → main`, otherwise, no proof | 1 | unchanged back-merge message plus the proof's cause |
| any other head or base | unchanged | unchanged |

Python API used by `release.py`: `provenance(develop, main) -> Proof(ok, reason, lines)`,
`adds_nothing(base, head)`, `RELEASE_BRANCH`.

`scripts/release.py release-branch --issue R --version X.Y.Z [--remote R]`

- Fetches `main`, `develop` and tags; refuses (exit 1, nothing created) unless: `<remote>/develop`
  has the section `[X.Y.Z]` and the commit `chore(release): #R vX.Y.Z (#…)`; tag `vX.Y.Z` does not
  exist; `chore/R-release-vX.Y.Z` exists neither locally nor on the remote; merging `main` into
  `develop` does not already give `develop`'s tree ("release from develop as usual"); the proof holds.
- Creates the local branch (R5), prints the proof lines, the branch and SHA, and the next steps:
  `git push -u <remote> chore/R-release-vX.Y.Z`, `release.py pr-body --issue R --version X.Y.Z`,
  `gh pr create --base main --head chore/R-release-vX.Y.Z --title "chore(release): #R vX.Y.Z"`,
  close the release pull request from `develop`, `af-merge --release`. Pushes nothing. Exit 0.

`scripts/merge-pr.sh <pr> --release`

- Head `develop` (unchanged) or `chore/<R>-release-vX.Y.Z` with the title exactly
  `chore(release): #R vX.Y.Z` (same R and version); anything else refuses
  ("--release is only for develop -> main or chore/<R>-release-vX.Y.Z -> main").
- Release branch: each round fetches `main` and `develop` and runs the check with
  `--head-ref <branch> --develop <remote>/develop`; exit 1 refuses with the check's message; the
  branch is never updated; after the head checks, a moved `main`, head or `develop` starts a new round.
- Develop head refused with the proof holding: the message's `<R>` and `<X.Y.Z>` are filled from the
  title.
- Merge: `gh pr merge <pr> --merge --match-head-commit <head> --subject "<title> (#<pr>)"`
  (unchanged); the last line names `release.py publish --version X.Y.Z`.

`scripts/release.py publish --version X.Y.Z`: `is_release_merge` also accepts
`Merge pull request #N from <owner>/chore/<R>-release-vX.Y.Z` when that pull request merged into
`main` at the commit with the release title; the train's subject is unchanged.

### Files

| File | Change |
|---|---|
| `scripts/ci/check_base_is_current.py` | `provenance()`, release branch case, `--develop`, messages |
| `scripts/release.py` | `release-branch` subcommand; `is_release_merge` head; docstring |
| `scripts/merge-pr.sh` | release branch head, per-round check with `develop`, filled command |
| `scripts/tests/test_check_base_is_current.py` | v0.4.0 topology: develop refused with the command, branch passes, stale and no-proof cases, `fix!:`, differing twins, next release usual |
| `scripts/tests/test_release.py` | `release-branch` creates and refuses; `publish` on a branch merge (train and GitHub subjects) |
| `scripts/tests/test_merge_pr_release.sh` | release branch merges with a merge commit; title mismatch, stale and no-proof refusals |
| `docs/runbooks/release.md` | §2: the three cases and the release branch commands |
| `docs/runbooks/merge-train.md`, `docs/tech.md` | the train row, `Base is current` row, release paragraphs |
| `docs/adr/ADR-0111-…md`, `docs/adr/README.md` | the new ADR (proposed), index row |
| `docs/requirements/changes.md` | CR-028 (proposed) with FR-32's new wording; `requirements.md` changes on its acceptance |
| `skills/af-merge/SKILL.md` (+ generated copies) | the release branch after a refusal |

## Quickstart (validation)

1. `python3 -m unittest scripts/tests/test_check_base_is_current.py scripts/tests/test_release.py`
2. `bash scripts/tests/test_merge_pr_release.sh`
3. On the real history (read-only), in a scratch clone at develop `7d9e4a47` and main `b2097606`:
   `python3 scripts/ci/check_base_is_current.py --base-ref main --head-ref develop --base b2097606
   --head 7d9e4a47 --develop 7d9e4a47` exits 1 and names `release.py release-branch`; with head
   `72f1e414` (#636's branch) and `--head-ref chore/629-release-v0.4.0` it exits 0 and reports
   `b2097606` ↔ `a5724c90`, equal patches.
4. The repository checks of `AGENTS.md` (sync `--check`, doc IDs, sources, unit tests, shell tests).

## Complexity Tracking

None.
