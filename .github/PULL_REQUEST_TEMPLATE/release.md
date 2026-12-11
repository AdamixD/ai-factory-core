<!-- Release pull request develop -> main (FR-32, ADR-0060). Rendered by
`scripts/release.py pr-body --issue <issue> --version <X.Y.Z>`; title `chore(release): #<issue> vX.Y.Z`. -->
Refs #{{issue}}

Spec: release `v{{version}}` (`develop` into `main`, ADR-0002, ADR-0060); no spec directory and no review round: each change was reviewed in its own pull request into `develop`, and the notes in the release-prep pull request.

## Release notes – v{{version}}
Since `v{{previous}}`; the section `[{{version}}]` of `CHANGELOG.md`, also the message of the annotated tag and the notes of the GitHub Release.

{{notes}}

## Checklist
- [ ] Title `chore(release): #{{issue}} v{{version}}`, base `main`, head `develop` – or the release branch `chore/{{issue}}-release-v{{version}}` when the train named it, and the proof lines `release.py release-branch` printed quoted in this description (ADR-0111)
- [ ] The release-prep pull request `chore(release): #{{issue}} v{{version}}` is merged into `develop`, and the notes above are its `CHANGELOG.md` section
- [ ] Merged with `af-merge --release` (merge commit, `scripts/merge-pr.sh <pr> --release`)
- [ ] After the merge, on the maintainer's one yes: `scripts/release.py publish --version {{version}}` with the asset list of `docs/runbooks/release.md` (draft Release, asset digests, annotated tag, push, publication)
- [ ] `git cat-file -t v{{version}}` prints `tag`, and the Release `v{{version}}` is published
