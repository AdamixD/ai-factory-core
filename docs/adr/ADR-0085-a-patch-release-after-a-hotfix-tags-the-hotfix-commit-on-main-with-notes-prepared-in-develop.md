---
status: accepted
date: 2026-12-09
decision-date: 2026-12-10
deciders: Adam Dąbkowski
supersedes:
superseded-by:
refines: ADR-0060, ADR-0065
---
# ADR-0085 A patch release after a hotfix tags the hotfix commit on main, with notes prepared in develop

## Context and Problem Statement
ADR-0065 brings a hotfix into `develop` (`fix/<N>-<slug>`) and then into `main`
(`hotfix/<N>-<slug>`, `scripts/merge-pr.sh --hotfix`). ADR-0060 releases only through
`develop`: `scripts/release.py prepare` computes the version from `<last tag on main>..develop`
and `publish` tags the merge commit of a `develop → main` release pull request (FR-32).

When `develop` already holds feature or breaking commits, the hotfix cannot be released:
since `v0.3.4`, `develop` holds `feat!` commits (#380, #373, #446), so `prepare` computes
`0.4.0` and refuses a lower `--version` (ADR-0060), and the tip of `main` after a hotfix is a
squash commit, not a release merge, so `publish` refuses it. A hand tag is forbidden (FR-32,
ADR-0060), and products sync only from annotated tags with a published Release (ADR-0021,
`generator/factory/product.py`). The first case is the hotfix of T-58 (#441), which the pilot
formula-maker needs as `v0.3.5` while E7 (#379) targets `v0.4.0` (found by the T-58 session,
2026-12-09; T-61, #448).

How does core release a patch version from `main` after a hotfix, and where do its notes live?

## Decision Drivers
- Nothing is tagged by hand; the version, the notes, the tag and the Release come from
  `release.py` (FR-32, ADR-0060).
- `main` receives only reviewed hotfixes and release merges (ADR-0065, ADR-0002); the merge
  train keeps its two modes into `main`, `--release` and `--hotfix`.
- The next `develop → main` release still merges without a back-merge: the merge gives
  `develop`'s tree (ADR-0066).
- The notes stay one text in the section, the tag message and the Release (ADR-0060), and are
  reviewed in a pull request before the tag.
- The same command never changes its meaning silently: a patch from `main` is asked for
  explicitly, like `merge-pr.sh --hotfix`.
- The tool reads refs, not the checked-out tree; `release.py` on `main` is the last release's.

## Considered Options
1. The patch's section through a release-prep pull request into `develop`; `publish --hotfix`
   tags the hotfix's squash commit at the tip of `main`; `main`'s `CHANGELOG.md` gets the
   section with the next release merge.
2. A release-prep pull request into `main` through a new merge-train mode, and the same
   section into `develop` through a second pull request.
3. The hotfix branch itself carries the section, so it reaches `develop` (through `fix/`) and
   `main`; the release is only the tag.
4. A release from `develop` with a lower version allowed (no new mode; the maintainer passes
   `--version 0.3.5`).

## Decision Outcome
Chosen option: "1", because it keeps the merge train and the next release merge unchanged and
reviews the notes in the usual lean pull request, at the one cost that the tagged tree's
`CHANGELOG.md` lacks its own section, which no product reads (maintainer, feature grilling of
#448, 2026-12-09).

- **Explicit mode.** `release.py prepare --hotfix --issue <R>` and
  `release.py publish --hotfix --version X.Y.Z` release a patch from `main`; without
  `--hotfix` both behave as in ADR-0060.
- **Where it runs.** From a checkout of `develop` (or any checkout holding this decision's
  `release.py`), on the refs `<remote>/main` and `<remote>/develop`. The change ships to
  `develop` like any change, never as a hotfix of its own.
- **The commits and the version.** The commits are `<last tag on main>..<remote>/main`. Each
  is the squash commit of a merged pull request `hotfix/<N>-<slug> → main` (one parent, the
  subject `fix: #<N> … (#<pull request>)`, the pull request merged at that commit, checked with
  `gh pr view`); anything else, or no commit, refuses. The version is the next patch of the
  last tag; `--version` refuses in this mode (a minor release is the usual release from
  `develop`). Several hotfixes may go into one patch.
- **The notes.** `prepare --hotfix` renders the section from those commits, writes it into
  `develop`'s `CHANGELOG.md` on `chore/<R>-release-vX.Y.Z` from `develop` with the release
  Task's row `done`, under the same release gate as any release (ADR-0076; a patch closes no
  epic); the pull request takes the lean path (ADR-0060).
- **The tag.** After that pull request merged and on the maintainer's yes, `publish --hotfix`
  checks again that the tip of `main` holds only hotfix squash commits since the last tag and
  that the version is the next patch, reads the section from `<remote>/develop`, and creates
  the draft Release, the annotated tag on the tip of `main`, its push and the publication as
  in ADR-0060; it closes the release Task's issue (the commit `chore(release): #<R> vX.Y.Z`
  on `develop`).
- **`main`'s `CHANGELOG.md`.** `main` never changes `CHANGELOG.md` itself; the section reaches
  it with the next release merge, which still gives `develop`'s tree (ADR-0066).
- **The next release's notes.** A hotfix lands as two squash commits with the same issue
  (ADR-0065). The usual `prepare` leaves out of `<last tag>..develop` only the twin of each
  hotfix released in a patch since the last release merge (the squash commits on `main`'s
  first-parent line from the last tag back to that merge): the last `develop` commit titled
  `fix: #<N>` (never `fix!:`) with the hotfix's issue N, committed no later than the hotfix,
  since ADR-0065 merges the pull request into `develop` first. It names each one in its log
  and in the release-prep commit, whose pull request quotes them (refined in the review of
  #448, 2026-12-10, on the maintainer's choice).

### Consequences
- Good: a hotfix reaches products as a patch tag without waiting for `develop`'s next release
  and without a hand tag; the train, ADR-0065 and ADR-0066 stay as they are.
- Good: the notes are reviewed in a pull request before the tag, and the tag message and the
  Release carry them as before.
- Good: the next release's notes do not list a fix its users already have.
- Bad: the tree tagged `vX.Y.Z` has no section `[X.Y.Z]` in `CHANGELOG.md`; it arrives on
  `main` with the next release merge. Products read the tag and the Release, not the file.
- Bad: the twin is found by issue number and commit time, not by content; a twin committed
  after its hotfix stays in the notes, and the review of the notes, which sees the left-out
  commits, corrects either case by hand.
- Bad: `release.py` has a second path to test, and the runbook a second section.

### Confirmation
- `scripts/tests/test_release.py`: `prepare --hotfix` computes the next patch while `develop`
  holds a `feat!` commit, writes the section on `develop`'s branch and refuses a `main` with
  anything but hotfix squash commits since its tag, an empty range and `--version`;
  `publish --hotfix` tags the tip of `main` with the notes from `develop` and refuses without
  the section; the usual `prepare` leaves out a released hotfix's `fix:` commit.
- The first real use: `v0.3.5` with the hotfix of T-58 (#441); after the next release
  `git show main:CHANGELOG.md` has the section `[0.3.5]` and `merge-pr.sh --release` merged
  without a back-merge.

## Pros and Cons of the Options

### 1. Section through `develop`, tag on `main`'s hotfix commit (chosen)
- Good: no new train mode; the notes are reviewed in the usual lean pull request; the next
  release merge stays clean because `main` never changes `CHANGELOG.md`.
- Bad: the tagged tree lacks its own section until the next release.

### 2. Release-prep pull request into `main` and a second into `develop`
- Good: the tagged tree's `CHANGELOG.md` holds its section.
- Bad: a third merge-train mode into `main` with its own rules and tests; two pull requests
  per patch whose sections must stay identical byte for byte, or the next release merge needs
  a back-merge (ADR-0066).

### 3. The section in the hotfix itself
- Good: no release-prep pull request; one text on both branches.
- Bad: the version is fixed before the release; two parallel hotfixes collide on one section;
  a section added after the last review round needs a round; `main`'s roadmap has no release
  row to set `done`.

### 4. A lower version from `develop`
- Good: no new mode.
- Bad: the notes and the tag would describe `develop`'s unreleased work under a patch number
  tagged on `main`, which holds none of it; it breaks ADR-0060's "never lower".

## More Information
- Refines ADR-0060 (a second release path: a patch from `main` after a hotfix) and ADR-0065
  (what follows a hotfix's merge into `main`); does not supersede them.
- Related: FR-32, FR-56, CR-019; ADR-0002, ADR-0006, ADR-0021, ADR-0066, ADR-0076;
  T-61 (#448), T-58 (#441); `docs/runbooks/release.md`.
