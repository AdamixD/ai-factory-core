# Runbook – product sync from a core release

Product sync brings a core release into an `ai-factory-<product>` repository as one pull
request (FR-07, ADR-0021, ADR-0064): the managed files, the UI catalogue, the generated
agent files and indexes, the `AGENTS.md` block and the Spec Kit layers of a release tag,
recorded in `.factory/manifest.json` and `.factory/factory.lock`. Until US-25 (#266) runs
it on every tag with a GitHub App, the maintainer runs it locally; afterwards the local run
stays the recovery path (ADR-0014, ADR-0021). The command, the formats and the exit codes
are in `docs/tech.md` ("Product sync").

## Before
- The release is published: an annotated tag `vX.Y.Z` on `main` and a published (not
  draft) GitHub Release (`docs/runbooks/release.md`, ADR-0060).
- A core clone and a product clone, `uv` installed, `gh` signed in with access to the
  product (issues, pushes, pull requests); the product's working tree is clean and
  `origin/develop` exists.

## 1. Sync and open the pull request
```bash
git -C <core> fetch origin main --tags
git -C <core> switch --detach vX.Y.Z
uv run <core>/generator/factory_sync.py --root <core> --product <product> --pr
```
Without `--pr` the command only writes the product's working tree, for a look first; run
`--check` to compare without writing. With `--pr` it:
1. creates the product issue `Sync ai-factory-core vX.Y.Z`, or reuses the one with exactly
   that title (open or closed), type Task when the owner has issue types
   (`docs/runbooks/issue-types.md`);
2. resets the branch `sync/<N>-core-vX.Y.Z` (N = that issue) from `origin/develop`, writes
   the files and commits `chore: #<N> sync ai-factory-core vX.Y.Z` (no commit and no pull
   request when nothing differs);
3. pushes with force-with-lease and creates, or edits, the pull request into `develop`;
   its body says `Closes #<N>`, links the Release and lists the changed, adopted, removed
   and conflicting files.

A rerun from the same tag reuses the issue, the branch and the pull request.

## 2. When it stops
| Message | Cause | What to do |
|---|---|---|
| HEAD is not an annotated tag `vX.Y.Z` | core is on a branch, a lightweight tag or another name | switch core to the release tag |
| tag not reachable from `origin/main` | the tag is not a release | use a release tag; fetch `main` |
| the core working tree is not clean | core has local changes or untracked files, so it is not exactly the release | stash or clean core, then rerun |
| `vX.Y.Z` differs from the tag on origin | the local tag is not the published one, or origin has none | fetch the release tag (`git fetch origin --tags --force`) and check it out |
| no GitHub Release `vX.Y.Z` | the tag has no Release | publish the Release (`docs/runbooks/release.md`) |
| Release `vX.Y.Z` is a draft | the Release is unpublished (ADR-0060) | publish the draft, then rerun |
| dirty working tree, missing `origin/develop` | the product clone is not ready | commit or stash; fetch `develop` |
| push rejected (force-with-lease) | someone changed the remote sync branch since the last fetch | fetch, check what changed, rerun |
| `gh` failed | not signed in or no access | fix `gh auth`, rerun: it edits or creates the pull request |

These stop with exit 2 (refused: guard, git state, a failed Spec Kit install, push or `gh`
failure); the product is switched back to its original branch with nothing staged, and a
pushed sync branch stays: a rerun continues. `--unreleased` (no guard) is only for core CI and
cannot open a pull request.

## 3. Conflicts
A managed file the product changed by hand (its hash differs from the manifest) is not
overwritten: sync keeps it, lists it as a conflict in the pull request body and exits 1;
the pull request is still opened and its `Core sync` check stays red (ADR-0013). The same
holds for a hand edit inside the `AGENTS.md` block and for a file core dropped but the
product changed. Resolve each conflict in one of two ways:
- **Take core's version**: in a normal product pull request, restore the content of the
  last sync (the file as it is at that sync's merge commit, whose hash the manifest holds:
  `git checkout <last sync commit> -- <path>`), merge it, then rerun the sync: an unchanged
  file is written with the tag's version. Do not delete the file instead: `develop` would then
  miss a managed file of the locked tag and that pull request's `Core sync` would be red.
- **Keep the change**: request it in core (an issue in ai-factory-core); the product keeps
  the conflict, and its sync pull request waits, until a core release carries the change.

Local customisation lives in `.factory/local/` and outside the `AGENTS.md` block; sync
never touches either. Spec Kit files edited by hand are replaced, not reported; template
changes go through `.specify/templates/overrides/` (constitution IV).

## 4. Merge
The pull request skips `Spec artefacts`, `Review record` and `Catalogue` when its diff
stays within the manifest's files (a file core dropped only as a deletion), the manifest,
the lock and the Spec Kit paths, and `AGENTS.md` changes only inside its block (ADR-0064);
`Commit messages`, `Core sync` and every other check run. The three checks use the exemption
helper as it is at the merge base, and `Core sync` (workflow `core-sync.yml`) runs on
`pull_request_target`, that is, as it is on `develop`: the pull request cannot change either
for itself. Any other file on the
branch removes the exemption: put a product change after a breaking core change in a
separate `feat/` or `fix/` pull request after the sync. Merge with `af-merge` when every
check is green.

### First sync of a product created before US-13
Such a product has no manifest and no lock: every file is written with the tag's version
and listed as adopted, with no conflicts. Its merge base has no exemption helper yet, so the
pull request is not exempt: `Catalogue` (which runs as it is at the merge base) fails once,
and so may `Spec artefacts` and `Review record`; `Core sync` does not run, because `develop`
has no `core-sync.yml` yet. The pull request body names the red `Spec artefacts`, `Review record` and `Catalogue` checks; the
maintainer overrides the failing exempting checks once (only this pull request), checks
locally that `uv run <core>/generator/factory_sync.py --root <core> --product <product>
--check` passes on the sync branch, and merges. Products created by `factory init` after the
release have the helper, the workflow and the lock from the start.

### Not synced yet
`Core sync` in a product without `.factory/factory.lock`, or with `tag: null` (made by init
from an untagged core), passes with the notice "not synced yet" until the first sync. It
always checks against `AdamixD/ai-factory-core`; the lock's `repository` is not used by CI.

## Adding a stack after a sync
A product grows by a stack package (e.g. `[react]` → `[react, fastapi]`, ADR-0047 rule 7) in
its own feature branch, from a core checkout at the tag its `.factory/factory.lock` names
(sync to the latest release first, step 1, and merge that):
```bash
git -C <core> checkout vX.Y.Z   # the lock's tag
uv run <core>/generator/factory_stack.py add fastapi --root <core> --product <product>
```
It refuses, writing nothing, when the lock names another tag ("sync it to vX.Y.Z first"),
the product differs from its lock, or a file it would write exists. Nothing is committed:
review the working tree and commit it in the feature's pull request, which is checked like
any `feat/` change (not a sync pull request). After a failure that names written files,
`git checkout -- . && git clean -fd` restores the product. Details: `docs/tech.md`
("Adding a stack to a product").

## For US-25
The sync GitHub App of US-25 needs `issues: write` besides `contents: write` and
`pull_requests: write`, because each sync creates or reuses the product's sync issue
(ADR-0064, beyond ADR-0021's list).
