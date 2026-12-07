# Feature Specification: Release versioning

**Feature Branch**: `feat/198-release-versioning`

**Created**: 2026-12-06

**Status**: Draft

**Input**: Issue #198 (type User Story, US-12 of core's roadmap, epic E3 #183). Implements
ADR-0060, accepted by the maintainer on 2026-12-06 with the amendments of #223 (PR #225), and
the requirements of CR-006: FR-32 (release versioning) and NFR-10 (the root `CHANGELOG.md`
takes the lean path), which replaces NFR-08. Fixes the deferred review findings of #224.

## Clarifications

### Session 2026-12-05 (maintainer, feature grilling of #198)

- Q: Which tool computes the version and the notes? → A: git-cliff 2.14.2, pinned, run through
  `uv` by the release script, locally; it pushes nothing.
- Q: Numbering in 0.x? → A: from the Conventional Commits since the last tag: a feature or a
  breaking change raises the minor version, anything else the patch version; the maintainer
  confirms or raises it, never lowers it; `1.0.0` only through an ADR.
- Q: Where is the CHANGELOG written? → A: the root `CHANGELOG.md` (Keep a Changelog 1.1.0), in a
  release-prep pull request into `develop` that changes only that file (lean path).
- Q: Tag and GitHub Release? → A: after the release pull request merges, one yes of the
  maintainer; the annotated tag and the Release carry the same notes; an existing tag is
  refused; never a lightweight tag.
- Q: Release pull requests? → A: both carry the release's issue in the title
  `chore(release): #<issue> vX.Y.Z`; the release pull request's description comes from a fixed
  template.
- Q: v0.1.0? → A: `CHANGELOG.md` gets `[0.1.0] - 2026-12-05`; the GitHub Release `v0.1.0` gets
  these notes at the release step with the maintainer's yes; the tag is not re-created.

### Session 2026-12-06 (maintainer, ADR-0060 amendments #223 and this session)

- Q: Order of the release step? → A: a draft Release with the notes and the listed assets, the
  digest of each asset checked against its local SHA-256, then the annotated tag, the push and
  the publication of the draft; a failure before the push deletes the draft and the local tag.
- Q: Permission to download and run git-cliff 2.14.2 from PyPI through `uv` in this session? →
  A: Yes ("Tak, zgoda").
- Q: Mapping of commit types to Keep a Changelog sections? → A: the proposal of the grilling:
  `feat` → Added, `fix` → Fixed, `perf` and `refactor` → Changed, a breaking change (`!` or a
  `BREAKING CHANGE` footer) → Changed marked **Breaking**; `docs`, `chore`, `ci`, `test`,
  `style`, `build`, `revert` and the release commits are left out.

## User Scenarios & Testing *(mandatory)*

### User Story 1 - The maintainer prepares a release (Priority: P1)

The maintainer starts a release of core from `develop`: the version is computed from the
commits since the last tag and the notes are written to `CHANGELOG.md` in a pull request into
`develop`, where they are reviewed.

**Why this priority**: every later step reads the version and the notes written here.

**Independent Test**: `scripts/tests/test_release.py` (prepare cases) on a throwaway repository.

**Acceptance Scenarios**:

1. **Given** the last tag `v0.1.0` on `main` and a `feat` commit on `develop` since then,
   **When** the release is prepared, **Then** the computed version is `0.2.0`.
2. **Given** only `fix` commits since the last tag, **When** prepared, **Then** the version is
   the next patch; **Given** a breaking change, **Then** the next minor version (in `0.y.z`).
3. **Given** a computed `0.2.0`, **When** the maintainer asks for `0.3.0`, **Then** `0.3.0` is
   used; **When** the maintainer asks for `0.1.5` or `1.0.0`, **Then** the script refuses and
   names the reason (lower than computed; `1.0.0` only through an ADR).
4. **Given** a prepared version, **Then** a branch `chore/<issue>-release-vX.Y.Z` from
   `develop` holds one commit `chore(release): #<issue> vX.Y.Z` that changes only the root
   `CHANGELOG.md`: the section `## [X.Y.Z] - <date>` above the earlier ones and its compare link.
5. **Given** that branch, **When** CI `Spec artefacts` runs, **Then** it takes the lean path.

### User Story 2 - The maintainer tags and publishes a merged release on one yes (Priority: P1)

After the release pull request `develop → main` merged through the train, the maintainer says
yes once; the annotated tag and the GitHub Release appear with the same notes and the listed
assets.

**Why this priority**: products sync only from an annotated tag (ADR-0021).

**Independent Test**: `scripts/tests/test_release.py` (publish cases) with a fake `gh` and a
local bare remote.

**Acceptance Scenarios**:

1. **Given** the merge commit `chore(release): #<issue> vX.Y.Z (#<pr>)` on `main`, **When** the
   step runs without the yes, **Then** no Release, no tag and no push exist afterwards.
2. **Given** the yes, **Then** a draft Release is created on that commit with the notes and the
   assets, each asset's digest equals its local SHA-256, the annotated tag `vX.Y.Z` is created
   on the commit (`git cat-file -t` prints `tag`) and pushed, and the draft is published.
3. **Given** the yes, **Then** the tag message after its title line, the Release notes and the
   version's `CHANGELOG.md` section are the same text.
4. **Given** an empty asset list, **Then** the Release has no asset.
5. **Given** a listed file that does not exist, **Then** the step names it and stops before any
   draft or tag.
6. **Given** an asset whose digest differs, **Then** the step names the asset, deletes the
   draft and creates no tag; a rerun starts from the beginning.
7. **Given** an existing tag `vX.Y.Z` (local or on the remote) or an existing Release, **Then**
   the step refuses and creates nothing.
8. **Given** a failing tag push, **Then** the draft and the local tag are deleted.
9. **Given** only the publication fails, **Then** the tag and the draft stay and the step names
   the runbook section for publishing by hand.

### User Story 3 - The release pull request and v0.1.0 carry the notes (Priority: P2)

The release pull request's description is the version's section plus a fixed checklist, and the
Release `v0.1.0` gets the notes of `[0.1.0]` without re-creating its tag.

**Why this priority**: one text for the notes everywhere; the first release gets its record.

**Independent Test**: `scripts/tests/test_release.py` (pr-body and notes cases).

**Acceptance Scenarios**:

1. **Given** `CHANGELOG.md` on `develop` with `[0.2.0]`, **When** the release description is
   rendered, **Then** it holds the template's checklist and that section's notes.
2. **Given** the Release `v0.1.0` and `[0.1.0]` in `CHANGELOG.md` on `main`, **When** the notes
   step runs with the yes, **Then** the Release's notes are the section and no tag is created.

### User Story 4 - The lean path covers the root `CHANGELOG.md` (Priority: P1)

**Independent Test**: `scripts/tests/test_check_spec_artifacts.sh`.

**Acceptance Scenarios**:

1. **Given** a pull request into `develop` that changes only `CHANGELOG.md` (or it and
   `docs/`), **Then** CI `Spec artefacts` passes on the lean path.
2. **Given** a pull request that changes `CHANGELOG.md` and code without a new spec directory,
   **Then** it fails and names the code path.
3. **Given** a `CHANGELOG.md` below the root (for example `docs/x/CHANGELOG.md` is `docs/`, but
   `stacks/x/CHANGELOG.md` is not), **Then** only the root file is lean.

### Edge Cases

- Only `docs`/`chore` commits since the last tag: git-cliff computes no bump; the script takes
  the next patch (FR-32 "anything else") and warns that the section has no entry, so the
  maintainer writes the notes by hand in the prep pull request.
- The last tag is not an ancestor of `develop` (the release merge commit lives only on
  `main`): the commit range is `<last tag>..develop`, which leaves out what the tag contains.
- A `CHANGELOG.md` section that already exists, or a tag that already exists, stops the prep.
- A dirty working tree stops the prep before it switches branches.
- Git strips lines starting with `#` from a tag message by default; the tag keeps the notes'
  `### Added` headings verbatim.
- No terminal and no `--yes`: the step refuses, like the merge train.

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: `cliff.toml` in the root MUST configure git-cliff 2.14.2 with the 0.x bump rules
  (`features_always_bump_minor = true`, `breaking_always_bump_major = false`), the Keep a
  Changelog 1.1.0 sections of the clarified mapping, tags `vX.Y.Z` only, and the release
  commits left out (FR-32).
- **FR-002**: A release script MUST compute the next version from the commits
  `<last tag v* on main>..develop`, accept from the maintainer only that version or a higher
  one below `1.0.0`, and write its section and compare link to the root `CHANGELOG.md` in a
  commit `chore(release): #<issue> vX.Y.Z` on `chore/<issue>-release-vX.Y.Z`; it pushes nothing.
- **FR-003**: The release script MUST, only after the maintainer's yes, create a draft Release
  on the release merge commit of `main` with the section as notes and the listed assets, check
  each asset's digest against its local SHA-256, create the annotated tag with the title and
  the section as its message, push it and publish the draft; it MUST refuse an existing tag or
  Release, stop on a missing file or a digest mismatch, and clean up as the scenarios say.
- **FR-004**: The release pull request's description MUST come from a fixed template in
  `.github/` filled with the version's section; the release script renders it.
- **FR-005**: The release script MUST set the notes of an existing Release from its
  `CHANGELOG.md` section on the maintainer's yes without touching the tag (for `v0.1.0`).
- **FR-006**: `scripts/ci/check_spec_artifacts.py` (and the router, which shares its rule) MUST
  treat the root `CHANGELOG.md` like `docs/` (NFR-10).
- **FR-007**: NFR-08 MUST become `deprecated (→ NFR-10)` and NFR-10 `implemented`, and every
  citation of NFR-08 outside `docs/` and `specs/` MUST cite NFR-10.
- **FR-008**: Constitution principle I MUST name the root `CHANGELOG.md` in the lean path
  (MINOR, 1.2.0 → 1.3.0, with a Sync Impact Report).
- **FR-009**: `CHANGELOG.md` MUST exist in the root with `[0.1.0] - 2026-12-05` generated up to
  `v0.1.0`.
- **FR-010**: `docs/tech.md` (git-cliff pin, release versioning, lean path),
  `docs/runbooks/release.md`, `docs/structure.md`, `AGENTS.md`, `af-merge` and the merge
  train's last line MUST describe the release path.
- **FR-011**: The deferred findings of #224 MUST be fixed or answered in this pull request.

### Key Entities

- **Release section**: `## [X.Y.Z] - YYYY-MM-DD` and its `### Added`/`### Changed`/`### Fixed`
  lists in `CHANGELOG.md`; its body is the notes of the tag, the Release and the release pull
  request.
- **Asset list**: files given to the release step; each is attached and checked by SHA-256.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: every Confirmation test of ADR-0060 passes in `scripts/tests/test_release.py`
  and `scripts/tests/test_check_spec_artifacts.sh`.
- **SC-002**: the existing checks of `AGENTS.md` pass, including `test_deprecated_citations.py`
  after NFR-08 is deprecated.
- **SC-003**: `CHANGELOG.md` `[0.1.0]` matches what `cliff.toml` generates up to `v0.1.0`.
- **SC-004**: the release `v0.2.0` (T-12) runs end to end through `docs/runbooks/release.md`
  (checked there, not in this pull request).

## Assumptions

- The pinned `gh` returns a draft Release by its tag name, and the GitHub REST API reports an
  asset's `digest` (`sha256:<hex>`); the end-to-end check is the release `v0.2.0` (T-12).
- The release step runs from a clone whose remote is the core repository, with push access for
  tags (`scripts/hooks/pre-push` blocks only `main` and `develop`).
- `.github/workflows/` changes here only after T-08 (#202, PR #226) has merged: the two NFR-08
  citations, and job `Sources` gets `setup-uv` and the tags so the git-cliff tests run in CI;
  ADR-0061 rule 1 with `CHANGELOG.md` is T-08's.

## Sources *(mandatory)*

| Source | Reference | Used for |
|---|---|---|
| Maintainer | grilling of #198 (2026-12-05); "Akceptuję" in #223 (2026-12-06); this session's answers (2026-12-06) | decisions and clarifications |
| ADR-0060, CR-006 | `docs/adr/`, `docs/requirements/changes.md` | the decision, FR-32, NFR-10 |
| git-cliff 2.14.2 | https://github.com/orhun/git-cliff (MIT OR Apache-2.0), PyPI `git-cliff==2.14.2`, run in this session 2026-12-06 | the tool, its bump rules and template |
| Keep a Changelog 1.1.0 | https://keepachangelog.com/en/1.1.0/ | the file format |
| #224 | deferred findings of #223 | FR-011 |
