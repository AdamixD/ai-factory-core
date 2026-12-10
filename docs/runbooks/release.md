# Runbook – release of core

A release of ai-factory-core takes two pull requests and one yes of the maintainer
(FR-32, ADR-0060): a release-prep pull request writes the version's section of the root
`CHANGELOG.md` into `develop`, the release pull request merges `develop` into `main`, and
on the yes `scripts/release.py publish` creates the annotated tag and the GitHub Release
with the same notes. A patch from `main` after a hotfix takes only the release-prep pull
request and the yes ("Patch release after a hotfix" below, FR-56, ADR-0085). Nothing is
tagged by hand; products sync only from annotated tags (ADR-0021). The tool details and
limits are in `docs/tech.md` ("Release versioning").

## Approval and workers

The approval of a gated step is taken by the session that runs the step, from the human's own
words there (ADR-0100, FR-59). A worker – a session or agent the lead started for an
item, or a helper it started – never runs a gated step on an approval relayed in a brief, a
report or a message, or assumed from the start of the item: it stops and returns the step to the
lead in its report, and the lead runs it after the human's yes in its own session.

Gated here: the merge of the release-prep pull request (step 1, and step 2 of the patch release),
the merge of the release pull request (`af-merge --release`, step 2) and the tag and Release
(step 3, and step 3 of the patch release). Opening the release-prep and release pull
requests follows `AGENTS.md`: a worker started for the release Task opens them on that start.

## Before
- The release has an open Task issue with a row in `docs/roadmap.md` (for example T-12 #204
  for `v0.2.0`); every item the stage gate names is done and `develop` is green. A minor
  release closes the current epic: every other item of Now is `done`, `dropped` or `deferred`
  (move the rest to another epic or horizon with `af-roadmap` first).
- `python3 scripts/ci/check_consistency.py` finds no drift: no row behind its closed issue, no
  ended row with an open issue, no open Task or User Story without a row, no `proposed` ADR,
  FR, NFR or CR that no open row cites (the maintainer accepts or rejects it first), and the
  repository deletes merged head branches. `prepare` runs it and refuses on drift (core T-41).
- A clone with push access, `gh` signed in, `uv` installed (git-cliff runs through it),
  `git config core.hooksPath scripts/hooks`, and a clean working tree.
- Node 26 (`node --version` prints `v26.*`) and npm: `publish` builds the dashboard's release
  asset `ai-factory-dashboard-vX.Y.Z.tar.gz` itself, from a temporary worktree of the commit it
  tags, and attaches it first (US-17, ADR-0062; the build takes a minute or two). Products install
  it through product sync (`docs/runbooks/product-sync.md`). Other assets: `--asset <file>`.

## 1. Prepare the notes (pull request into `develop`)
```bash
python3 scripts/release.py prepare --issue <issue>
```
It checks the release gate (above; a refusal lists every cause and leaves no branch), then
prints the last release, the computed version and the branch
`chore/<issue>-release-vX.Y.Z` with one commit `chore(release): #<issue> vX.Y.Z` that
changes `CHANGELOG.md` and sets the release Task's row `done` in `docs/roadmap.md` – on a
minor release the current epic's row too. The maintainer confirms the version or raises it
(`--version X.Y.Z`, never lower, below `1.0.0`); a raise is rerun from `develop`
(`git switch develop && git branch -D chore/<issue>-release-vX.Y.Z`).
A fix a patch already released (below) is not listed again: for each hotfix released in a
patch since the last release merge, `prepare` leaves out its twin on `develop` (the last
commit `fix: #<N>` with its issue, never `fix!:`, committed no later than the hotfix) and
names it in its output and in the commit message (`left out <sha> '<subject>': #<N> was
released in vX.Y.Z as <sha>`, ADR-0085). Quote those lines in the pull request description
and check them when you read the section; a later fix of the same issue stays listed.

Read the section and edit it by hand where the generated lines need it (wording, a
missing decision worth naming, a warning about an empty section); keep the headings and
the compare link. Then the lean path: `af-code-review` (axis `spec`, the notes), `af-pr`
with the title `chore(release): #<issue> vX.Y.Z` and `Refs #<issue>` (the release issue
closes after the tag), and `af-merge`.

## 2. Release pull request (`develop` → `main`)
```bash
git fetch origin
body="$(mktemp)"
python3 scripts/release.py pr-body --issue <issue> --version X.Y.Z > "$body"
gh pr create --base main --head develop --title "chore(release): #<issue> vX.Y.Z" --body-file "$body"
```
Opening it needs the maintainer's approval like any pull request. Merge it with
`af-merge --release` (`scripts/merge-pr.sh <pr> --release`); its last line names the next
step.

### `main` ahead of `develop` (the back-merge, #290, ADR-0066)
After every release `main` holds its release merge commit, which `develop` never gets
(pull requests into `develop` are squashed), so the next release pull request shows
`develop` behind `main`. The train never updates `develop` with `main`: only a merged pull
request moves `develop` (GR-GIT-004). With `--release` it merges `main` and `develop`
locally (`git merge-tree`, `scripts/ci/check_base_is_current.py`, the same check as CI
`Base is current`, GR-GIT-005) and:
- the result is `develop`'s tree (main's extra commits are release merges, or hotfixes
  already in `develop`, ADR-0065): it logs `merging without an update` and merges the
  release pull request as it is;
- `main` adds content (a hotfix whose change on `develop` differs, a merge conflict): it
  refuses (exit 1) and merges nothing. Back-merge through a pull request: an issue of type
  Bug, a branch `fix/<N>-back-merge-main` from `develop`, `git merge origin/main` on it
  (resolve conflicts in favour of what `main` runs), `af-code-review`, `af-pr`, `af-merge`
  (squash into `develop`). Then rerun `af-merge --release`.

Never run `gh pr update-branch` or the "Update branch" button on the release pull request:
both push a merge commit straight to `develop`, and `Through a pull request` then fails on
`develop`, which stops the train for every pull request (v0.2.0, #290).

## 3. Tag and Release (one yes)
`af-merge` asks once. On the maintainer's yes, from the same clone:
```bash
python3 scripts/release.py publish --version X.Y.Z --yes   # add --asset <file> per extra asset
```
Before the yes it logs `asset ai-factory-dashboard-vX.Y.Z.tar.gz: sha256 <hex> (dashboard, built
from <sha>)`. Done when it prints `published the Release vX.Y.Z`; it then closes the release issue and, on a
minor release, the issue of every epic row that is `done`, with the comment `Released in
vX.Y.Z.` (a failed close is a warning: close it by hand). Check:
```bash
git fetch origin --tags && git cat-file -t vX.Y.Z     # prints: tag
gh release view vX.Y.Z --json isDraft,tagName,assets
```
Then move the stage with `af-roadmap` when the release closes it.

## Patch release after a hotfix (FR-56, ADR-0085)
A hotfix reaches `develop` and `main` through two pull requests (ADR-0065, `af-merge
--hotfix`). When `develop` holds features or breaking changes that are not released, the
usual release cannot ship the hotfix alone; this path releases it as the next patch of
`main`'s last tag. The maintainer decides when; several hotfixes may share one patch.

1. **Before.** A release Task with a row in Now (for example "Release `v0.3.5`"), as above;
   the hotfixes are merged into `main` with `--hotfix`. Work in a checkout of `develop`:
   `release.py` on `main` is the last release's and has no `--hotfix` (the commands read
   `origin/main` and `origin/develop`, not the checked-out tree).
2. **Prepare the notes** (pull request into `develop`):
   ```bash
   git switch develop && git pull
   python3 scripts/release.py prepare --hotfix --issue <issue>
   ```
   The commits are `<last tag>..origin/main`; each must be the squash of a merged pull
   request `hotfix/<N>-<slug> → main` (read with `gh pr view`), and a merge commit, any
   other commit, a breaking `fix!:` or no commit refuses. The version is the next patch
   (`--version` refuses: a higher version is the usual release). It writes the section into
   `develop`'s `CHANGELOG.md` on `chore/<issue>-release-vX.Y.Z` with the release row `done`,
   under the same release gate (a patch closes no epic). Then the lean path as in step 1:
   `af-code-review`, `af-pr` (`chore(release): #<issue> vX.Y.Z`, `Refs #<issue>`), `af-merge`.
   There is no release pull request into `main`: `main` already holds the hotfixes.
3. **Tag and Release** (one yes), from the `develop` checkout:
   ```bash
   python3 scripts/release.py publish --hotfix --version X.Y.Z --yes
   ```
   It checks the commits again, reads the section from `origin/develop` (it refuses when it is
   missing or does not name the pull request of every hotfix on `main` since the tag: a
   hotfix merged after the prep pull request goes into the section through another pull
   request into `develop` first), tags the tip of `main` and publishes the Release as in
   step 3, and closes the release issue and no epic. The exit codes are those below.
4. **After.** `CHANGELOG.md` on `main` has no section `[X.Y.Z]` until the next release
   merge brings `develop`'s file; products read the tag and the Release, not the file. The
   next release pull request merges as above (`main` adds nothing `develop` lacks).

## When it stops
- Exit 1 (refused): nothing was created. The message names the cause: an existing tag or
  Release, a missing asset file, no Node 26, a commit without `dashboard/package.json`, a failed
  `npm ci` or `npm run build` of the dashboard (the message ends with npm's last lines; fix the build
  on `develop` through a pull request – the worktree is already removed), an `--asset` named like
  the dashboard archive, `main` not at the release merge commit (the merge train's subject, or GitHub's default merge subject of the merged release pull request `develop` → `main`, #290), no `--yes`.
  With `--hotfix` also: no commit on `main` since the last tag, a commit there that is not
  the squash of a merged `hotfix/<N>-<slug> → main` pull request (a merge, another subject
  or head, an unreadable pull request), a `fix!:` hotfix, `--version` on `prepare`, a
  version that is not the next patch, no section on `develop`, or a hotfix the section
  does not name.
- Exit 2 (failed and cleaned up): a failed create, a digest mismatch (the message names
  the asset) or a failed push. The draft and the local tag were deleted; fix the cause
  and rerun the same command from the beginning. If the message says a draft could not
  be deleted, delete it on the Releases page first.
- Exit 3 (publication failed): the annotated tag is pushed and the draft Release exists.
  Do not rerun `publish` (the tag now exists); publish the draft by hand, below. Until
  then a product sync to that tag (US-13) stops and names the unpublished Release.

### Publish a draft by hand
```bash
gh release edit vX.Y.Z --draft=false --verify-tag
gh release view vX.Y.Z --json isDraft,tagName      # isDraft: false, tagName: vX.Y.Z
```
or open the draft on the repository's Releases page, check that it points at the tag
`vX.Y.Z`, and press "Publish release".

## Notes of an earlier Release (`v0.1.0`)
`v0.1.0` was tagged by hand before this runbook; its section `[0.1.0]` reaches `main`
with the first release after it. At that release's step 3, with the same yes:
```bash
python3 scripts/release.py notes --version 0.1.0 --yes
```
It replaces the notes of the Release `v0.1.0` with its `CHANGELOG.md` section on `main`;
the tag `v0.1.0` is not re-created.
