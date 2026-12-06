---
status: accepted
date: 2026-12-05
decision-date: 2026-12-06
deciders: Adam Dąbkowski
supersedes:
superseded-by:
---
# ADR-0060 Release versioning with git-cliff, a release-prep pull request, and the notes in the tag and the GitHub Release

## Context and Problem Statement
Core's first release (`v0.1.0`, 2026-12-05) went through the merge train
(`scripts/merge-pr.sh 215 --release`, merge commit `d46bfda` on `main`). The
annotated tag was then made by hand with a three-line message. The GitHub Release
was created later from the "Release notes" section of the description of #215.
Nothing computed the version, and nothing records what changed in a file of the
repository. The maintainer judged the result unprofessional.

What is already decided:
- ADR-0002: `main` and `develop` take no direct pushes, and every merge goes
  through the train. A bot that pushes to `main` is ruled out.
- ADR-0021: products sync only from an annotated tag `vX.Y.Z` on `main`, and
  `factory.lock` records the tag and the SHA.
- ADR-0018 deferred semantic-release "until core has releases". Core now has one.
- ADR-0019 and NFR-08: a pull request into `develop` that changes anything
  outside `docs/` and `specs/` needs a new spec directory.
- NFR-07: commit subjects follow Conventional Commits with the issue number
  (`feat: #12 …`), so the history on `develop` can be parsed.
- ADR-0061 rule 1: a pull request in core that changes only `docs/**`,
  `specs/**` or the root `README.md` skips `Init smoke` and `Template smoke`,
  because the generator never reads those paths.
- ADR-0062 ("Distribution to products"): at each release core attaches the
  dashboard's static bundle to the GitHub Release as an asset, and the sync
  pull request checks its SHA-256 (US-17).

The release pull request's head is `develop` itself. A file written for the
release therefore has to reach `develop` before that pull request opens.

How is a core release versioned, which artefacts carry its notes, and who
approves each step?

## Decision Drivers
- No direct pushes and no bot on `main` (ADR-0002); the maintainer says yes to
  every outward step (tag, Release).
- One source for the notes: `CHANGELOG.md`, the tag, the GitHub Release and the
  release pull request say the same thing.
- The version says something to products: a sync pull request (ADR-0021, US-13)
  can tell a patch from a minor release.
- Deterministic and runnable locally, with a pinned tool, like the other tools
  in `docs/tech.md`.
- The fewest new exceptions to the process (NFR-07, NFR-08).

## Considered Options
1. git-cliff run by the release script, with a release-prep pull request into
   `develop` for `CHANGELOG.md`
2. release-please (bot release pull request, tag by the action)
3. semantic-release in CI on `main`
4. Our own script built on the Conventional Commits parser of `check_commits.py`

The maintainer considered these placements for the `CHANGELOG.md` section:
- a release-prep pull request that changes only the root `CHANGELOG.md` (chosen);
- `docs/CHANGELOG.md`, which fits the current lean path;
- a `release/vX.Y.Z` branch with a back-merge (gitflow);
- no file, with the notes only in the tag and the Release.

## Decision Outcome
Chosen option: "1", because git-cliff computes the version and the notes
deterministically and pushes nothing, so the tag and the Release stay steps of
the merge train behind the maintainer's yes. This matches ADR-0002 and ADR-0021.
The maintainer chose it on 2026-12-05 in the feature grilling of #198 (US-12).

- **Tool**: git-cliff 2.14.2 (https://github.com/orhun/git-cliff,
  MIT OR Apache-2.0, released 2026-09-18). It is pinned in `docs/tech.md` and run
  through `uv` from its PyPI package. Its configuration is `cliff.toml` in the
  root of the repository. The `docs/tech.md` pin carries the PyPI wheel and the
  tag commit.
- **Version** (SemVer 2.0.0; in `0.y.z` the rule is ours, SemVer §4): it is
  computed from the Conventional Commits since the last tag `v*` on `main`.
  Before 1.0.0, a feature or a breaking change raises the minor version and
  anything else raises the patch version
  (`[bump] features_always_bump_minor = true`,
  `breaking_always_bump_major = false`). The maintainer confirms the computed
  version or raises it, and never lowers it. `1.0.0` comes only through an ADR.
  When a stage gate in `docs/roadmap.md` names a number that the computed version
  does not reach, the gate means the release that closes the stage.
- **Release issue**: every release has a Task issue in the roadmap (for example
  T-12 for `v0.2.0`). The release-prep and release pull requests both carry it in
  the title `chore(release): #<issue> vX.Y.Z` (NFR-07 unchanged).
- **Release prep**: a pull request into `develop` through the train on
  `chore/<issue>-release-vX.Y.Z`. It changes only the root `CHANGELOG.md`
  (Keep a Changelog 1.1.0): the section `[X.Y.Z] - <date>` that git-cliff
  generates and that is edited by hand where needed, plus the compare links. It
  takes the lean path: NFR-08 is extended to the root `CHANGELOG.md`
  (CR-006, NFR-10), and the review line in the description reviews the notes.
  The generator never reads `CHANGELOG.md`, so the pull request also skips
  `Init smoke` and `Template smoke` (ADR-0061 rule 1, amended below).
- **Release**: the pull request `develop → main` from a fixed template. Its
  description is the version's `CHANGELOG.md` section plus a checklist. It is
  merged with `merge-pr.sh --release` as today (a merge commit).
- **Tag and Release**: after the merge, the train asks once. On the
  maintainer's yes it does four things, in this order:
  - creates the GitHub Release `vX.Y.Z` as a draft on the merge commit of
    `main`, with the version's full `CHANGELOG.md` section as its notes and the
    listed assets (see "Release assets"); a draft creates no tag;
  - creates the annotated tag `vX.Y.Z` on that merge commit, with the title and
    the same section as its message;
  - pushes the tag;
  - publishes the draft, which then points at the pushed annotated tag.

  It refuses an existing tag and never makes a lightweight tag. Without the yes,
  nothing is created. A step that stops before the tag is pushed deletes its
  draft and its local tag, so nothing remains and a rerun starts from the
  beginning. If only the publishing fails, the tag and the draft stay, and the
  maintainer publishes the draft by hand (`docs/runbooks/release.md`). Until
  then a product sync to that tag (US-13) stops with a message that names the
  unpublished Release, because a draft's assets cannot be fetched.
- **Release assets**: a release may attach files to its GitHub Release. Today
  it attaches none; from US-17 it attaches the dashboard's static bundle
  (ADR-0062). The release script takes the list of files to attach from the
  start, so US-17 only adds the bundle to the list. The script computes each
  file's SHA-256 and attaches the files to the draft. It checks that the digest
  GitHub reports for each asset equals that SHA-256 before it creates the tag. A
  missing file or a mismatch stops the step: the script names the file, deletes
  the draft and creates no tag. So a pushed tag always has its assets checked,
  and a product never syncs (ADR-0021) to a tag whose assets failed the check.
- **v0.1.0**: `CHANGELOG.md` gets `[0.1.0] - 2026-12-05`, generated up to
  `v0.1.0`. With the maintainer's yes at the release step, the GitHub Release
  `v0.1.0` gets these notes (`gh release edit`). The published tag `v0.1.0` is
  not re-created.
- **Amends ADR-0018**: its consequence that semantic-release on `main` is
  deferred until core has releases; this ADR decides release versioning instead.
- **Amends ADR-0019**: the lean path also covers a pull request that changes only
  the root `CHANGELOG.md`, and the release-prep pull request takes the branch
  `chore/<issue>-release-vX.Y.Z` instead of `docs/<issue>-<slug>`. The rest of
  ADR-0018 and ADR-0019 stands.
- **Amends ADR-0061**: rule 1 also lists the root `CHANGELOG.md`, so a pull
  request that changes only `docs/**`, `specs/**`, the root `README.md` or the
  root `CHANGELOG.md` skips `Init smoke` and `Template smoke`. T-08 (#202)
  implements it in the workflows with the rest of ADR-0061's skip rules. The rest of ADR-0061 stands.
- **Amends constitution principle I** (MINOR, 1.2.0 → 1.3.0): the lean path covers
  `docs/` and the root `CHANGELOG.md`. The constitution lies outside `docs/`, so the
  amendment, with its Sync Impact Report, lands in US-12's full-path pull request
  together with the NFR-10 check and the `AGENTS.md` wording, not in the pull
  request of this decision.

### Consequences
- Good: the version follows the commits, and products read patch versus minor
  from it (ADR-0021).
- Good: one text for the notes in `CHANGELOG.md`, the tag, the Release and the
  release pull request. The maintainer reviews it in the release-prep pull
  request before anything is published.
- Good: no bot and no token with `contents: write` in CI; every outward step
  is the maintainer's yes.
- Good: the release script already takes assets, so the dashboard bundle
  (US-17) needs no change to the release step.
- Bad: two pull requests per release (prep and release).
- Bad: a new pinned tool (a Rust binary from PyPI) in the release path.
- Bad: one more lean-path case in `check_spec_artifacts.py` (NFR-10) and a MINOR
  amendment of constitution principle I.

### Confirmation
- Tests in `scripts/tests/` (US-12):
  - the computed version follows the 0.x rules;
  - no tag is created without the yes;
  - an existing tag is refused;
  - the tag is annotated (`git cat-file -t` prints `tag`);
  - the notes of the tag, the Release and the section are identical;
  - each listed asset is attached with a digest equal to its local SHA-256, an
    empty list attaches nothing, and a missing file stops the step before the
    tag;
  - a digest mismatch names the asset, deletes the draft and creates no tag,
    and a rerun then starts from the beginning.
- CI `Spec artefacts` accepts a pull request that changes only `CHANGELOG.md` as
  lean and rejects one that changes `CHANGELOG.md` and code without a spec
  (NFR-10).
- The path-list test of T-08 puts the root `CHANGELOG.md` in rule 1 of
  ADR-0061.
- The release `v0.2.0` (T-12) runs end to end through `docs/runbooks/release.md`.

## Pros and Cons of the Options

### 1. git-cliff, release prep into `develop`
- Good: deterministic, local, pushes nothing; 0.x bump rules and a Keep a
  Changelog template built in; one binary, pinned.
- Good: the tag lands on the merge commit of `main`, as ADR-0021 requires.
- Bad: a release-prep pull request and a lean-path exception.

### 2. release-please (v17.12.0, action v5.0.0)
- Good: widely used; it maintains the release pull request and the version.
- Bad: with `target-branch: develop`, it tags a commit on `develop`, not the
  merge commit on `main` (ADR-0021). With `main`, its `CHANGELOG.md` commit
  reaches `main` without `develop` and needs a back-merge (ADR-0002).
- Bad: a bot with `contents: write` and its own pull requests outside the
  train.

### 3. semantic-release (v26.0.1)
- Good: fully automatic.
- Bad: it tags and publishes on every push to `main`, without the
  maintainer's yes.
- Bad: `@semantic-release/git` pushes the `CHANGELOG.md` commit to `main`
  (ADR-0002), which is why ADR-0018 deferred it.
- Bad: it brings a Node toolchain into core's scripts.

### 4. Our own script
- Good: no dependency; it reuses the NFR-07 parser.
- Bad: we would write and maintain the bump rules, the Keep a Changelog
  template and their tests.

### Placement: `docs/CHANGELOG.md`
- Good: it fits the current lean path, with no change to NFR-08.
- Bad: it is not where readers, GitHub and dependency bots look for a
  changelog.

### Placement: `release/vX.Y.Z` branch
- Good: the release commit is made on the release branch.
- Bad: it changes ADR-0002 and `merge-pr.sh` (`--release` takes only
  `develop`), and it needs a back-merge.

### Placement: no file
- Good: it needs no extra pull request.
- Bad: the repository keeps no history of its releases.

## More Information
- Accepted by the maintainer on 2026-12-06 ("Akceptuję") with the amendments of
  #223, after the decision merged as `proposed` in #219 (issue #218); acceptance
  recorded in issue #223.
- Related: FR-07, FR-32 and NFR-10 (CR-006), FR-33, NFR-07, NFR-08; ADR-0002,
  ADR-0018, ADR-0019, ADR-0021, ADR-0061, ADR-0062; US-12 (#198), US-17, T-08
  (#202), T-12 (#204), T-17 (#218), T-19 (#223); Bug #217 (the review comment of
  a release pull request).
- Amended on 2026-12-06, before acceptance (#223), after ADR-0061 and ADR-0062
  were accepted: release assets and the root `CHANGELOG.md` in ADR-0061 rule 1.
- Keep a Changelog 1.1.0: https://keepachangelog.com/en/1.1.0/
- SemVer 2.0.0: https://semver.org/spec/v2.0.0.html
