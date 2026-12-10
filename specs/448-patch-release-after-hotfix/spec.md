# Feature Specification: A patch release from main after a hotfix

**Feature Branch**: `feat/448-patch-release-after-hotfix`

**Created**: 2026-12-10

**Status**: Draft

**Input**: User description: "Issue #448, type feat. T-61: a patch release from `main` after a hotfix while `develop` already holds feature or breaking commits (grounded input: the decisions of the feature grilling of #448, 2026-12-09/10; FR-56, CR-019, ADR-0085)."

## Clarifications

### Session 2026-12-09/10 (maintainer, feature grilling of #448, `af-grilling`)

Facts checked before the grilling: `origin/main` holds `v0.3.4` and `origin/develop` holds `feat!`
commits since it (#380, #373, #446), so `release.py prepare` computes `0.4.0` and refuses a lower
`--version` (ADR-0060); `publish` accepts only the merge commit of a `develop → main` release pull
request; `CHANGELOG.md` is identical on `main` and `develop`; product sync reads the annotated tag
and the published GitHub Release, never `CHANGELOG.md` (`generator/factory/product.py`);
`process_rules.ALLOWED_TYPES` gives `hotfix/` and `fix/` only to Bug issues.

- Q: Where does a patch's `CHANGELOG.md` section go? → A: through a release-prep pull request into
  `develop` (lean path, `chore/<R>-release-vX.Y.Z` from `develop`); `publish --hotfix` tags the
  hotfix's squash commit at the tip of `main` with the section read from `develop`; `main`'s
  `CHANGELOG.md` gets the section with the next `develop → main` release merge.
- Q: Where does the tool run from? → A: a checkout of `develop`, on the refs `<remote>/main` and
  `<remote>/develop`; this change merges only into `develop`, never as a hotfix.
- Q: How is the mode chosen and the version computed? → A: an explicit `--hotfix` on `prepare`
  and `publish`; the commits are `<last tag on main>..<remote>/main`, each the squash commit of a
  merged pull request `hotfix/<N>-<slug> → main` (one parent, subject `fix: #<N> … (#<PR>)`,
  checked with `gh pr view`), otherwise a refusal; no commit refuses too; the version is the next
  patch of the last tag; `--version` refuses in this mode; several hotfixes may share one patch.
- Q: Does the next release's notes list a hotfix a patch already released? → A: no; the usual
  `prepare` leaves out each commit `fix: #<N>` of `<last tag>..develop` whose N is that of a
  `fix:` commit reachable from the last tag and not from `develop`, and logs each one it leaves out.
- Q: Which issue does a patch release use? → A: its own release Task with a row in Now; the
  release-prep commit sets that row `done`; `publish --hotfix` closes the issue (found through the
  commit `chore(release): #<R> vX.Y.Z` on `develop`) and no epic.
- Q: Requirement and decision records? → A: CR-019 adds FR-56 (FR-32 unchanged); ADR-0085 refines
  ADR-0060 and ADR-0065; the maintainer accepted all three on 2026-12-10.
- Q: What guides the maintainer to the patch release? → A: the `af-merge` skill names it after a
  `--hotfix` merge, with the runbook; `scripts/merge-pr.sh` and the router stay unchanged.

### Session 2026-12-10 (`/speckit-clarify`)

- Q: Does `publish --hotfix` refuse when a hotfix on `main` since the last tag is missing from
  the section on `develop` (a hotfix merged after the release-prep pull request)? → A: yes; each
  hotfix's pull request number must appear in the section, otherwise it refuses and names the
  hotfix; the tag is always the tip of `main`, so the section is completed through a new pull
  request into `develop` before the tag.

### Session 2026-12-10 (maintainer, review round 1 findings R1-1 and R1-2)

- Q: Which `develop` commits does the usual `prepare` leave out? → A: only the twin of each
  hotfix released in a patch since the last release merge: the last `develop` commit
  `fix: #<N>` (never `fix!:`) with the hotfix's issue, committed no later than the hotfix; a
  later fix of the same issue stays; the left-out commits are named in the log and in the
  release-prep commit, which the pull request quotes (option "A with additions", after an
  independent analysis; FR-56 and ADR-0085 refined to match).

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Release a hotfix as a patch (Priority: P1)

After a hotfix merged into `develop` and `main` (ADR-0065), the maintainer releases it as the
next patch of `main`'s last release, while `develop` holds unreleased features, so products can
sync the fix without waiting for the next minor release.

**Why this priority**: the pilot formula-maker needs T-58's hotfix (#441) as `v0.3.5`; without
this, nothing can tag it, and a hand tag is forbidden.

**Independent Test**: in a scratch repository with `v0.3.4` on `main`, a `feat!` commit on
`develop` and a hotfix squash on `main`, `prepare --hotfix` writes `[0.3.5]` on a release-prep
branch from `develop`, and after that branch is on `develop`, `publish --hotfix --version 0.3.5`
tags the tip of `main` with that section and publishes the Release.

**Acceptance Scenarios**:

1. **Given** `main` holds one hotfix squash commit after `v0.3.4` and `develop` holds a `feat!`
   commit, **When** the maintainer runs `prepare --hotfix --issue <R>`, **Then** the computed
   version is `0.3.5`, the branch `chore/<R>-release-v0.3.5` from `develop` holds one commit
   `chore(release): #<R> v0.3.5` with the section `[0.3.5]` listing that hotfix under Fixed and
   the release Task's row `done`, and nothing is pushed.
2. **Given** that section is on `develop` and the maintainer confirmed, **When** they run
   `publish --hotfix --version 0.3.5 --yes`, **Then** the annotated tag `v0.3.5` points at the tip
   of `main` with the section as its message, the GitHub Release `v0.3.5` is published with the
   same notes, and the release Task's issue is closed while every epic issue stays open.
3. **Given** two hotfixes merged into `main` since `v0.3.4`, **When** the maintainer prepares
   the patch, **Then** both appear in `[0.3.5]`.

---

### User Story 2 - Refuse what is not a hotfix release (Priority: P1)

A patch from `main` must never tag something other than reviewed hotfixes; the tool refuses,
leaving nothing behind, whenever `main` does not hold exactly hotfix squash commits since its
last tag.

**Why this priority**: a tag cannot be taken back once products sync it (ADR-0021).

**Independent Test**: each refusal case below in the scratch repository exits with the refusal
code and leaves no branch, tag or Release.

**Acceptance Scenarios**:

1. **Given** no commit on `main` since its last tag, **When** `prepare --hotfix` runs, **Then**
   it refuses and names the empty range.
2. **Given** a commit on `main` since the tag that is not the squash of a merged
   `hotfix/<N>-<slug> → main` pull request (a merge commit, another subject, another head),
   **When** `prepare --hotfix` or `publish --hotfix` runs, **Then** it refuses and names the commit.
3. **Given** `--version` with `prepare --hotfix`, or a `publish --hotfix --version` other than the
   next patch, **When** it runs, **Then** it refuses.
4. **Given** no section `[X.Y.Z]` on `develop`, **When** `publish --hotfix` runs, **Then** it
   refuses and names the release-prep pull request as the missing step.
5. **Given** a hotfix merged into `main` after the release-prep pull request, so the section does
   not name its pull request, **When** `publish --hotfix` runs, **Then** it refuses and names that
   hotfix.

---

### User Story 3 - The next release does not repeat a released hotfix (Priority: P2)

When the maintainer later prepares the usual release from `develop`, its notes leave out the
`develop` copy of a hotfix a patch already released, and the log names what was left out.

**Why this priority**: notes that list the same fix twice tell users of the patch that the
minor release fixes something they already have.

**Independent Test**: in the scratch repository after `v0.3.5`, the usual `prepare` writes
`[0.4.0]` without the hotfix's `develop` commit and logs it as left out.

**Acceptance Scenarios**:

1. **Given** `v0.3.5` tags a hotfix of issue N on `main` and `develop` holds the squash
   `fix: #N …` of the same hotfix, **When** the usual `prepare` runs, **Then** `[0.4.0]` does not
   list it, and the log and the release-prep commit name the commit, `v0.3.5` and its hotfix.
2. **Given** a `fix:` commit on `develop` of an issue no hotfix touched, **When** the usual
   `prepare` runs, **Then** it is listed as before.
3. **Given** a later `fix: #N` on `develop` after the patch, a `fix!: #N`, or a usual release
   since the patch, **When** the usual `prepare` runs, **Then** that commit is listed.

---

### Edge Cases

- The tip of `main` is still the release merge of the last tag (no hotfix): `--hotfix` refuses
  both commands.
- `prepare --hotfix` runs from an old checkout: an old `release.py` has no `--hotfix` and stops
  with a usage error; the runbook names the `develop` checkout.
- The tag `vX.Y.Z` or its Release already exists, or the branch `chore/<R>-release-vX.Y.Z`
  exists: refused as in a usual release.
- The release gate fails (issue closed, no roadmap row, drift): refused as in a usual release,
  without the epic rule (a patch closes no epic).
- A hotfix titled `fix!:` (breaking): refused, a breaking change is never a patch.
- A hotfix squash on `main` whose pull request cannot be read on GitHub: refused, the check
  cannot pass on guesswork.
- `publish --hotfix` after a usual release-prep for a minor version merged: the version is not
  the next patch, refused.

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: `prepare` and `publish` MUST accept `--hotfix`; without it they MUST behave as
  before (FR-32).
- **FR-002**: With `--hotfix`, the commits MUST be `<last tag on main>..<remote>/main`, and the
  command MUST refuse unless there is at least one and each is the squash commit of a merged pull
  request whose head is `hotfix/<N>-<slug>`, whose base is `main`, whose merge commit is that
  commit and whose title is `fix: #<N> …` or `fix(<scope>): #<N> …`, the hotfix title of the
  merge train; a breaking `fix!:` hotfix refuses, since a breaking change is never a patch
  (FR-56, ADR-0085, ADR-0060).
- **FR-003**: With `--hotfix`, the version MUST be the next patch of the last tag; `prepare`
  MUST refuse `--version`, and `publish` MUST refuse any other `--version`.
- **FR-004**: `prepare --hotfix` MUST render the section from those commits, run the release
  gate (ADR-0076) without the epic rule, and commit the section and the release Task's row `done`
  as `chore(release): #<R> vX.Y.Z` on `chore/<R>-release-vX.Y.Z` from `<remote>/develop`,
  pushing nothing.
- **FR-005**: `publish --hotfix` MUST read the notes from the section on `<remote>/develop`,
  refuse when it is missing or does not name the pull request of every hotfix commit since the
  last tag, and then create the draft Release, the annotated tag on the tip of
  `<remote>/main`, its push and the publication with the same checks, clean-up and exit codes as
  a usual publish (ADR-0060).
- **FR-006**: `publish --hotfix` MUST close the release Task's issue named by the commit
  `chore(release): #<R> vX.Y.Z` on `<remote>/develop`, and no epic issue.
- **FR-007**: The usual `prepare` MUST leave out of the notes, of
  `<last tag>..<remote>/develop`, only the twin of each hotfix released in a patch since the
  last release merge (the last commit `fix: #<N>`, never `fix!:`, with the hotfix's issue and
  committed no later than it), and MUST name each one in its log and in the release-prep commit.
- **FR-008**: The release runbook, `docs/tech.md` ("Release versioning") and the `af-merge` skill
  MUST describe the patch release after a hotfix, including that it runs from a `develop`
  checkout.

### Key Entities

- **Hotfix commit**: a single-parent commit on `main` after the last tag, the squash of a merged
  pull request `hotfix/<N>-<slug> → main` titled `fix: #<N> …` (or with a scope).
- **Patch release**: the version `X.Y.Z+1` of the last tag, its section on `develop`, its
  annotated tag on the tip of `main` and its GitHub Release.
- **Twin of a released hotfix**: the last `develop` commit `fix: #<N>` (never `fix!:`) with the
  issue N of a hotfix released in a patch since the last release merge, committed no later than
  that hotfix.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: A hotfix merged into `main` can be released as the next patch with two commands
  and one pull request, without a hand tag, while `develop` holds a breaking change.
- **SC-002**: Every refusal case in User Story 2 leaves no branch, tag or Release behind.
- **SC-003**: The next usual release's notes list a fix that a patch already released zero
  times, and its log names every commit it left out.
- **SC-004**: The usual release path behaves as before: every existing release test passes
  unchanged.

## Assumptions

- Hotfix pull requests into `main` merge only through `merge-pr.sh --hotfix`, which squashes
  with the subject `<title> (#<PR>)` (ADR-0065).
- The usual `develop → main` release after a patch merges without a back-merge, because `main`
  never changes `CHANGELOG.md` itself and the hotfix's change is already on `develop` (ADR-0066).
- GitHub is reachable through `gh` for the pull request checks, as for the usual release.
- The `v0.3.5` release of T-58's hotfix, and T-58's roadmap rows, are not part of this change.

## Sources *(mandatory)*

| Source | Reference | Used for |
|---|---|---|
| #448 | issue body, 2026-12-09 | the problem and the scope |
| FR-56 | accepted 2026-12-10 | the requirement this spec implements |
| FR-32 | `docs/requirements/requirements.md` | the usual release path that stays unchanged |
| CR-019 | `docs/requirements/changes.md` | the change request that adds FR-56 |
| ADR-0085 | accepted 2026-12-10 | the chosen release path and its costs |
| ADR-0060 | accepted | release versioning, notes as one text, refusal and clean-up rules |
| ADR-0065 | accepted | the hotfix's two branches and its squash into `main` |
| ADR-0066 | accepted | the next release merge without a back-merge |
| ADR-0076 | accepted | the release gate and the issues `publish` closes |
| #441 | T-58 hotfix findings, 2026-12-09 | the first use, `v0.3.5` |
