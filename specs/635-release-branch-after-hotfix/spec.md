# Feature Specification: A release branch when main holds a hotfix that develop later extended

**Feature Branch**: `fix/635-release-branch-after-hotfix`

**Created**: 2026-12-11

**Status**: Draft

**Input**: User description: "Issue #635, type fix (Bug, P1). Release path when main holds a hotfix whose twin develop later extended (grounded input: the decisions of the feature grilling of #635, 2026-12-11; FR-32, FR-56, NFR-03; ADR-0060, ADR-0065, ADR-0066, ADR-0085)."

## Clarifications

### Session 2026-12-11 (maintainer, feature grilling of #635, `af-grilling`)

Facts checked before the grilling: after the patch `v0.3.5` from `main` (#447, `b2097606`),
`develop` held the twin `a5724c90` and later extended the same lines (#484, #490); the release
pull request `develop → main` (#633) conflicted in `git merge-tree` in six files and
`merge-pr.sh --release` refused (GR-GIT-005); a squashed back-merge cannot change `develop`, since
the merged tree equals `develop`'s tree (#634); `v0.4.0` was released by the maintainer's override
from `chore/629-release-v0.4.0` = `develop` + a merge of `main` (#636). The twins have the same
patch-id (`git cherry origin/develop origin/main` marks `b2097606` as `-`), and merging `main`'s
last release merge commit `7fe029cf` into `develop` gives `develop`'s tree. GitHub refuses to merge a
pull request that conflicts, so the commit that resolves the conflict must exist on a branch.

- Q: Which path does the release take when `main` holds a hotfix whose twin `develop` later
  extended? → A: option (a), the best long-term option within the current model: a pull request
  into `main` from a release branch `chore/<R>-release-vX.Y.Z` that is `develop`'s tip plus a merge
  of `main` whose tree is `develop`'s tree, merged by `merge-pr.sh --release` with a merge commit
  `chore(release): #R vX.Y.Z (#PR)`, which `release.py publish` accepts. No merge commit on
  `develop`, no ruleset change. Rejected: (c) a merge commit into `develop` (needs the `develop`
  ruleset to allow merge commits for every pull request, in products too) and (b) preventing the
  divergence (cannot be enforced with squash-only `develop`); tags-only releases with maintenance
  branches (ADR-0066 option 4) remain a possible separate decision.
- Q: How is it proven that `main` adds nothing `develop` lacks when `git merge-tree` conflicts?
  → A: by provenance, with git only: L is the last merge commit on `main`'s first-parent line;
  merging L into `develop` gives `develop`'s tree (ADR-0066's rule), and every commit after L on
  that line is a hotfix squash `fix: #N … (#PR)` whose twin `fix: #N …` is on `develop`, committed
  no later than the hotfix (ADR-0065, ADR-0085). Equal patch-ids are logged as extra evidence;
  twins that differ pass, because their difference was reviewed in the `fix/` pull request into
  `develop`.
- Q: When does a release go through a release branch? → A: only when needed: on the usual
  release pull request from `develop`, `merge-pr.sh --release` refuses as today and, when the
  proof holds, names `release.py release-branch`, which creates the branch; the usual release is
  unchanged.
- Q: Does FR-32 change? → A: yes, through CR-028 (proposed); the maintainer accepts or rejects it.
- Q: Does CI check the release branch too? → A: yes, one check for the train and CI `Base is
  current` (`scripts/ci/check_base_is_current.py`, ADR-0066); the change is additive for products.
- Q: What is the release branch called? → A: `chore/<R>-release-vX.Y.Z`, the release-prep
  branch's name (deleted when the prep pull request merged), as for `v0.4.0`; GR-GIT-001 and the
  title rules stay unchanged.

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Release through the merge train after a hotfix that develop extended (Priority: P1)

After a patch release from `main` (ADR-0085), `develop` changed the lines of the hotfix's twin
again. At the next release the maintainer's release pull request from `develop` is refused; the
refusal names one command that creates a release branch, and that branch's pull request merges
into `main` through the merge train, is tagged and published, with no override.

**Why this priority**: without it the next hotfix-then-release stops the release again, as for
`v0.4.0`, and only the maintainer's override outside ADR-0002, ADR-0060 and ADR-0066 gets through.

**Independent Test**: in a scratch repository that reproduces the topology of `v0.4.0` (a release
merge on `main`, a hotfix squash on `main`, its twin on `develop`, a later `develop` commit that
edits the same lines), the release pull request from `develop` is refused with the command named;
the command creates the branch; the train merges the branch's pull request; `publish` tags its
merge commit.

**Acceptance Scenarios**:

1. **Given** `main` holds a hotfix squash after its last release merge, `develop` holds its twin
   and a later change of the same lines, **When** the train runs on the release pull request from
   `develop`, **Then** it refuses, merges nothing, and names `release.py release-branch` with the
   issue and the version.
2. **Given** the same state and the release-prep pull request merged, **When** the maintainer
   runs `release.py release-branch --issue R --version X.Y.Z`, **Then** it creates the local branch
   `chore/R-release-vX.Y.Z`: `develop`'s tip plus one merge commit of `main` whose tree is
   `develop`'s tree; it prints the proof (each hotfix with its twin, and whether their patches are
   equal) and the next steps, and pushes nothing.
3. **Given** the pull request `chore/R-release-vX.Y.Z → main` titled `chore(release): #R vX.Y.Z`,
   **When** the train runs with `--release`, **Then** it checks that the head contains `main`'s and
   `develop`'s tips, that its tree is `develop`'s tree and that the proof holds, and merges it with
   a merge commit `chore(release): #R vX.Y.Z (#PR)`.
4. **Given** that merge, **When** the maintainer runs `release.py publish --version X.Y.Z`,
   **Then** it tags the merge commit with the section of `CHANGELOG.md` as for any release.
5. **Given** that release, **When** the next release pull request from `develop` reaches the
   train, **Then** it merges as the usual case (`main` adds nothing `develop` lacks).

---

### User Story 2 - CI checks the release branch like the train (Priority: P2)

The pull request from a release branch into `main` gets the same answer from CI `Base is current`
as from the train, so a branch with another tree than `develop`'s, or without the proof, is red
before anyone tries to merge it.

**Why this priority**: ADR-0066 keeps one check for the train and CI; a green check on a wrong
branch would mislead the maintainer.

**Independent Test**: run the check on a release branch whose tree differs from `develop`'s and
on one whose proof fails; both fail with the cause named, and the correct branch passes.

**Acceptance Scenarios**:

1. **Given** a release branch whose tree differs from `develop`'s tip, **When** the check runs,
   **Then** it fails and says to recreate the branch from `develop`'s tip.
2. **Given** a release branch while `main` holds a commit that is neither a release merge nor a
   hotfix with a twin on `develop`, **When** the check runs, **Then** it fails and names that
   commit and the back-merge through a pull request into `develop`.
3. **Given** a pull request into `main` from any other head than `develop` or a release branch,
   or into `develop`, **When** the check runs, **Then** it behaves exactly as before.

---

### User Story 3 - The runbook and the decision record name the path (Priority: P2)

The release runbook, the ADR and the requirement say which way the release takes in each case:
the usual release from `develop`, the squashed back-merge when `main` holds content `develop`
lacks, and the release branch when `develop` holds `main`'s hotfixes but the merge conflicts.

**Why this priority**: the runbook's back-merge was the path that could not work for `v0.4.0`;
the next release must not follow it into the same stop.

**Independent Test**: read `docs/runbooks/release.md` §2: each refusal message of the train
points at a subsection that names its commands.

**Acceptance Scenarios**:

1. **Given** the train's refusal on the release pull request, **When** the maintainer opens the
   runbook, **Then** §2 names, for that refusal, either the release branch or the back-merge, with
   the commands.

### Edge Cases

- `develop` moves after the branch was created (a new pull request merged): the branch's tree no
  longer equals `develop`'s tip, so the train and CI refuse and say to recreate the branch.
- `main` moves after the branch was created (a new hotfix): the head no longer contains `main`'s
  tip; the train refuses and never updates the branch; the maintainer recreates it.
- `main` holds a hotfix without a twin on `develop`, a commit that is not a hotfix squash, or a
  last release merge that adds content: no proof; the train and `release-branch` refuse and name
  the back-merge through a pull request into `develop` (ADR-0066).
- `main` has no merge commit on its first-parent line: no proof; refuse.
- The merge of `develop` and `main` does not conflict and gives `develop`'s tree: the usual release
  merges; `release-branch` refuses and says to release from `develop`.
- The release-prep pull request has not merged (no section `[X.Y.Z]` on `develop`), the tag
  `vX.Y.Z` exists, or the branch exists locally or on the remote: `release-branch` refuses and
  creates nothing.
- The twins' patches differ (the `fix/` pull request resolved a conflict): the proof holds and the
  output says that the patches differ, naming both commits.
- A breaking hotfix `fix!: #N`: its twin `fix!: #N` counts like a `fix: #N` twin.
- The release branch is merged by GitHub's button: `publish` accepts GitHub's default merge subject
  only from head `develop` or the release branch of that version.

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: The base check MUST keep its current answers for every pull request whose head is
  not a release branch into `main`: a head that contains its base passes; the release pull request
  `develop → main` passes when merging `main` into `develop` gives `develop`'s tree.
- **FR-002**: When the release pull request `develop → main` fails that check, the message MUST
  name `release.py release-branch` when the provenance proof holds, and otherwise the back-merge
  through a pull request into `develop` (as today), and in both cases MUST NOT suggest "Update
  branch".
- **FR-003**: The provenance proof MUST hold exactly when `main`'s first-parent line has a last
  merge commit L, merging L into `develop`'s tip gives `develop`'s tip's tree, and every commit
  after L on that line has one parent, a hotfix squash subject `fix[(scope)][!]: #N … (#PR)`, and a
  twin on `develop` (a commit reachable from `develop` and not from L, titled `fix[(scope)][!]: #N `, committed no later
  than the hotfix); it MUST report, for each hotfix, its twin and whether their patch-ids are equal.
- **FR-004**: A pull request into `main` from a release branch `chore/<R>-release-vX.Y.Z` MUST pass
  the base check only when its head contains `main`'s tip and `develop`'s tip, its tree equals
  `develop`'s tip's tree, and the provenance proof holds for `develop`'s and `main`'s tips; each
  failure MUST be named with its way out.
- **FR-005**: `release.py release-branch --issue R --version X.Y.Z` MUST refuse, creating nothing,
  unless `develop` has the section `[X.Y.Z]`, the tag `vX.Y.Z` does not exist, the branch
  `chore/R-release-vX.Y.Z` exists neither locally nor on the remote, the usual merge of `main` into
  `develop` does not give `develop`'s tree, and the provenance proof holds; otherwise it MUST create
  the local branch `chore/R-release-vX.Y.Z` as `develop`'s tip plus one merge commit of `main`'s tip
  with `develop`'s tree and a Conventional Commits subject with issue R, print the proof and the
  next steps (push, the pull request with the title `chore(release): #R vX.Y.Z` and the body from
  `release.py pr-body`, closing the release pull request from `develop`), and push nothing.
- **FR-006**: `merge-pr.sh --release` MUST accept head `develop` (unchanged) or a release branch
  `chore/<R>-release-vX.Y.Z` whose pull request is titled `chore(release): #R vX.Y.Z` with the same
  R and version; for a release branch it MUST run the base check of FR-004 against the fetched tips
  of `main` and `develop`, never update the branch, refuse (exit 1) on any failure, and merge with a
  merge commit `<title> (#PR)` at the checked head.
- **FR-007**: `release.py publish` MUST accept as the release merge the train's subject (unchanged)
  and GitHub's default merge subject of a merged release pull request whose head is `develop` or
  the release branch `chore/<R>-release-vX.Y.Z` of that version.
- **FR-008**: After a release through a release branch, the next release pull request from
  `develop` MUST merge as the usual case when `develop` changed nothing of `main` since.
- **FR-009**: `docs/runbooks/release.md`, `docs/tech.md`, ADR-0111 (proposed) refining ADR-0060,
  ADR-0066 and ADR-0085, and CR-028 (proposed) amending FR-32 MUST describe the release branch, the
  proof, and when each way out applies.

### Key Entities

- **Release branch**: `chore/<R>-release-vX.Y.Z` → `main`; `develop`'s tip plus one merge of
  `main`'s tip, tree equal to `develop`'s tip.
- **Last release merge (L)**: the last merge commit on `main`'s first-parent line.
- **Hotfix and twin**: a hotfix squash on `main` after L and the `fix: #N` commit on `develop` with
  the same issue N (ADR-0065, ADR-0085).
- **Provenance proof**: L adds nothing `develop` lacks, and every hotfix after L has its twin.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: The next release after a hotfix that `develop` extended reaches `main`, its tag and
  its Release with no override: zero hand merges and zero exceptions recorded.
- **SC-002**: The v0.4.0 topology, reproduced in a scratch repository, goes through refusal, branch,
  train merge and tag in the tests, and the next release from `develop` merges as the usual case.
- **SC-003**: Every existing test of the train, the base check and the release tool passes unchanged.
- **SC-004**: Each refusal names exactly one way out, and the runbook has a subsection for it.

## Assumptions

- Hotfixes reach `main` only through `merge-pr.sh --hotfix` after their pull request into `develop`
  (ADR-0065), so their squash subject carries the issue and the twin lands on `develop` first.
- `main` changes only by release merges and hotfix squashes (ADR-0002, ADR-0065).
- The clone that runs the train and CI has `main` and `develop` fetched with full history
  (`fetch-depth: 0`) and git 2.38 or later (ADR-0066).
- Products receive `check_base_is_current.py` and `merge-pr.sh` as managed copies; for them the
  change is additive and their release from `develop` is unchanged.
- Opening the release branch's pull request needs the maintainer's approval like any pull request.

## Sources *(mandatory)*

**Jira**: –

| Source | Reference | Used for |
|---|---|---|
| #635 | issue body, 2026-12-11 | the defect, the expected result and the options |
| #634 | the maintainer's comment "Opcja 2: z gałęzi", 2026-12-11 | the v0.4.0 path and why a squashed back-merge cannot help |
| #636 | merged as `5fd8b3ec`, head `72f1e414` | the release branch that the train must now run |
| FR-32 | register row | the release pull request and the tag on its merge commit (amended by CR-028) |
| FR-56 | register row | the patch release from `main` and the twin rule |
| NFR-03 | register row | the base check and its release exception (unchanged) |
| ADR-0002 | accepted | merge train, squash into `develop`, merge commit into `main` |
| ADR-0060 | accepted | the release path and `publish` |
| ADR-0065 | accepted | a hotfix lands in `develop` first, then in `main` |
| ADR-0066 | accepted | the release train never updates `develop`; one base check |
| ADR-0085 | accepted | the patch release and the twin found by issue and time |
