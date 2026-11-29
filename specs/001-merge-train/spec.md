# Feature Specification: Merge train and branch protection by convention

**Feature Branch**: `chore/1-merge-train`

**Created**: 2026-11-29

**Status**: Draft

**Input**: User description: "Implement vault ADR-0021 in ai-factory-core (issue #1): the repository is private on a GitHub Free personal account, so server-side branch protection, rulesets and merge queue are unavailable. Protect `main` and `develop` by convention plus local and CI checks, and serialise merges with a merge train: a script and an `af-merge` skill that update a pull request to the tip of its base, wait for green CI and merge (squash into `develop`, merge commit for a release into `main`). Add a CI check that fails a pull request whose head does not contain the base tip, a versioned pre-push hook and agent deny rules that block pushes to `main` and `develop`, find out why the first push did not trigger CI, and update `docs/` in the same pull request."

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Merge a pull request through the merge train (Priority: P1)

A maintainer (or an agent acting with the maintainer's confirmation) wants to merge
an approved pull request into `develop` so that the exact code that lands has passed
CI on top of the current `develop`, even when other pull requests were merged in the
meantime.

**Why this priority**: It is the only merge path allowed by the decision and the
main protection against a broken `develop` while several branches are open at once.

**Independent Test**: Open two pull requests touching the same module, merge the
first with the merge train, then run the merge train on the second and observe that
it is first updated with the first change, re-tested and only then merged.

**Acceptance Scenarios**:

1. **Given** a pull request into `develop` whose head already contains the tip of
   `develop` and whose checks are green, **When** the maintainer runs the merge train
   and confirms, **Then** the pull request is squash-merged and nothing else changes.
2. **Given** a pull request whose head does not contain the tip of `develop`,
   **When** the maintainer runs the merge train, **Then** the branch is updated with
   the tip of `develop`, the train waits for the checks on the updated head and merges
   only when they are green.
3. **Given** the tip of `develop` moves while the train is waiting for checks,
   **When** the checks finish, **Then** the train updates the branch again and repeats
   the cycle instead of merging.
4. **Given** the checks on the updated head fail, **When** the train sees the result,
   **Then** it stops without merging and reports the failing checks.
5. **Given** the latest commit of `develop` has failing or missing CI, **When** the
   maintainer runs the merge train, **Then** it refuses to merge and says why.
6. **Given** any situation, **When** the train is about to merge, **Then** it asks the
   maintainer for confirmation unless confirmation was given explicitly for this run.

---

### User Story 2 - Preview a merge without changing anything (Priority: P1)

A maintainer wants to see what the merge train would do for a pull request (base
state, whether an update is needed, checks, merge method) without updating, waiting
or merging.

**Why this priority**: It makes the train safe to try and is how the feature is
tested before its own pull request is merged.

**Independent Test**: Run the train in preview mode on an open pull request and
verify that the pull request, its branch and the base are unchanged afterwards.

**Acceptance Scenarios**:

1. **Given** an open pull request, **When** the maintainer runs a preview, **Then** the
   train prints each step it would take and makes no change on GitHub.

---

### User Story 3 - Release `develop` into `main` (Priority: P2)

A maintainer wants to release by merging `develop` into `main` with a merge commit,
through the same train.

**Why this priority**: Releases are rarer than feature merges but follow the same
safety rules.

**Independent Test**: Run the train in release mode on a `develop → main` pull
request in preview, then for real when a release is due.

**Acceptance Scenarios**:

1. **Given** a pull request from `develop` into `main`, **When** the maintainer runs
   the train in release mode, **Then** it merges with a merge commit, never a squash.
2. **Given** a pull request that is not `develop → main`, **When** release mode is
   requested, **Then** the train refuses.
3. **Given** a `develop → main` pull request, **When** the train runs without release
   mode, **Then** it refuses, because a release must not be squashed.

---

### User Story 4 - Stale pull requests are visible in CI (Priority: P2)

A reviewer wants a pull request whose head does not contain the tip of its base to be
marked as failing, so that a stale branch is not merged by mistake.

**Why this priority**: It is a signal for humans who bypass the train; the train
itself re-checks currency right before merging.

**Independent Test**: Push a branch created from an older commit of `develop`, open a
pull request and observe the failing check; update the branch and observe it pass.

**Acceptance Scenarios**:

1. **Given** a pull request whose head lacks the tip of its base at the time CI runs,
   **When** CI runs, **Then** the currency check fails with a message naming the base
   tip and how to update.
2. **Given** a pull request whose head contains the base tip, **When** CI runs,
   **Then** the currency check passes.

---

### User Story 5 - Direct pushes to protected branches are blocked locally (Priority: P2)

A developer or an agent working in a clone wants an accidental push to `main` or
`develop` to be rejected before it reaches GitHub.

**Why this priority**: GitHub cannot block it on this plan; local blocks are the only
technical barrier.

**Independent Test**: Enable the hook in a clone, try to push to `develop` and to a
work branch; the first is rejected, the second goes through.

**Acceptance Scenarios**:

1. **Given** the versioned hook is enabled, **When** anyone pushes to `main` or
   `develop` (including by refspec such as `HEAD:develop`), **Then** the push is
   rejected with a message pointing to the merge train.
2. **Given** the hook is enabled, **When** anyone tries to delete `main` or `develop`
   on the remote, **Then** the push is rejected.
3. **Given** the hook is enabled, **When** a work branch is pushed, **Then** the push
   proceeds.
4. **Given** an agent session in this repository, **When** the agent tries to push to
   `main`/`develop` or force-push, **Then** the agent's tool permissions deny it.

---

### User Story 6 - CI runs after every merge to a protected branch (Priority: P3)

A maintainer wants CI to run on every push to `develop` and `main`, so the train can
tell whether `develop` is green.

**Why this priority**: The first push to the new repository did not trigger CI; the
"develop is green" rule depends on it.

**Independent Test**: After a merge into `develop`, a CI run exists for the new tip.

**Acceptance Scenarios**:

1. **Given** a merge into `develop`, **When** GitHub processes the push, **Then** a CI
   run for the new tip of `develop` exists and its result is visible to the train.

### Edge Cases

- The pull request is closed, merged, a draft, or targets a branch other than
  `develop`/`main`: the train refuses.
- The branch update hits a merge conflict: the train stops and asks for a manual
  rebase/merge.
- New commits are pushed to the pull request while the train waits: the merge is
  rejected because the head changed, and the train repeats the cycle.
- No CI run exists for the base tip yet (for example, still queued): the train waits
  briefly, then refuses with a clear message.
- The update-and-wait cycle repeats many times because `develop` keeps moving: the
  train stops after a fixed number of rounds.
- Two people run the train at the same time on different pull requests: not prevented;
  the second merge is caught by the head check and repeats the cycle (documented
  residual risk).
- A push uses `--no-verify` or a clone without the hook: not blockable locally;
  covered by convention and the CI signal.

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: The merge train MUST accept a pull request number and an optional
  release mode, and refuse pull requests that are not open, are drafts, or target a
  base other than `develop` (normal mode) or `main` from `develop` (release mode).
- **FR-002**: Before any change, the merge train MUST verify that the latest commit of
  the base branch has a successful CI result, and refuse otherwise.
- **FR-003**: When the pull request head does not contain the base tip, the merge
  train MUST update the branch with the base tip on the server.
- **FR-004**: The merge train MUST wait for all checks on the current head and stop
  without merging if any check fails.
- **FR-005**: Immediately before merging, the merge train MUST re-read the base tip
  and the head; if the base moved, it MUST repeat the cycle; it MUST merge only the
  exact head that passed the checks.
- **FR-006**: The merge train MUST squash-merge into `develop` and use a merge commit
  for `develop → main`.
- **FR-007**: The merge train MUST ask for interactive confirmation before merging,
  unless confirmation is passed explicitly for that run.
- **FR-008**: The merge train MUST provide a preview mode that reports every step and
  makes no change.
- **FR-009**: The merge train MUST stop after a bounded number of update rounds.
- **FR-010**: An agent skill (`af-merge`) MUST be the agent's entry point to the
  merge train and MUST obtain the maintainer's confirmation in the session before a
  real merge.
- **FR-011**: CI MUST fail a pull request whose head does not contain the base tip at
  the time CI runs.
- **FR-012**: A versioned pre-push hook MUST reject pushes that update or delete
  `main` or `develop`, and the repository instructions MUST say how to enable it.
- **FR-013**: Agent settings committed to the repository MUST deny pushes to `main`
  and `develop` and force pushes.
- **FR-014**: CI MUST run on pushes to `develop` and `main`; the reason the first push
  did not trigger it MUST be recorded.
- **FR-015**: `docs/` MUST describe the merge train, the hooks and the protection by
  convention in the same pull request, including new requirement rows and the
  migrated ADR.
- **FR-016**: The source of the `af-merge` skill and the copy that Claude Code loads
  MUST be identical, checked by CI, until the generator replaces the copy.

### Key Entities

- **Pull request under merge**: number, base, head commit, checks state.
- **Base tip**: latest commit of the base branch and its CI result.
- **Train round**: one update → wait → verify cycle; bounded in number.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: 100% of merges into `develop` after this feature land on a head whose
  checks passed on top of the then-current `develop` (verified from the merge record).
- **SC-002**: A pull request that is stale at CI time is marked failing in 100% of
  tried cases.
- **SC-003**: A push to `main` or `develop` from a clone with the hook enabled is
  rejected in 100% of tried forms (branch name, refspec, deletion).
- **SC-004**: A preview run leaves the pull request, its branch and the base
  unchanged.
- **SC-005**: Every merge into `develop` after this feature has a CI run on the
  resulting tip.

## Assumptions

- One maintainer today; concurrent merge trains are rare and their residual race is
  accepted (vault ADR-0021, option 1).
- The maintainer's GitHub CLI session has rights to update branches and merge.
- Server-side protection is unavailable (GitHub Free, private repository); a merge
  button click in the web UI cannot be prevented.
- The first pull request of this feature is merged without the merge train, as a
  documented exception, because the train does not exist on `develop` yet.
- Conflicts in files appended by every pull request (requirements register, ADR
  index) are out of scope (F1.10).
