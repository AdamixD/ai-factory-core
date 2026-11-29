# Feature Specification: Work branches and spec directories named after the GitHub issue

**Feature Branch**: `chore/12-branch-template`

**Created**: 2026-11-29

**Status**: Draft

**Input**: User description: "Issue #12, roadmap F1.3. PoC and adoption of the branch naming `{type}/{number}-{slug}` (constitution, 'Branching and Delivery': types `feat`, `fix`, `chore`, `docs`, `refactor`, `spike`, `hotfix`, `sync`; number = GitHub issue number) with Spec Kit's own primitives, without forking Spec Kit (constitution IV, pin in `.factory/speckit.lock.json`, drift test). Today `/speckit-specify` creates no branch and numbers `specs/NNN-…` sequentially, which diverges from issue numbers; the workaround is manual. Find out what the pinned Spec Kit's `git` extension offers, compare (a) installing it with a template, (b) a small core-owned extension or `before_specify` hook, (c) keeping the manual workflow; record the decision as a proposed ADR answered by the maintainer; implement it; update `docs/`. Also add F1.9 (PR #2) and F1.10 (PR #11) to 'Done' in `docs/roadmap.md`."

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Start a feature from an issue (Priority: P1)

A developer (or an agent) starts a feature with the specify command and names the
GitHub issue. The work branch `<type>/<issue>-<slug>` is created from `develop`
and the spec directory is `specs/<issue, 3 digits>-<slug>`, with no manual git
commands and no sequential number that differs from the issue.

**Why this priority**: Every feature starts this way; a wrong branch or spec number
breaks the link between issue, branch, spec and pull request.

**Independent Test**: In a clone, run the branch step for issue 12, type `chore`,
short name `branch-template`; observe the branch `chore/12-branch-template` from
`develop` and the spec directory name `specs/012-branch-template`.

**Acceptance Scenarios**:

1. **Given** a clean `develop` and issue #12, **When** the feature is started with
   type `chore`, **Then** the branch is `chore/12-branch-template`, based on
   `develop`, and the spec directory is `specs/012-branch-template`.
2. **Given** type `hotfix`, **When** the feature is started, **Then** the branch is
   based on `main`.
3. **Given** no issue number in the input, **When** the feature is started,
   **Then** the agent asks for it instead of inventing or auto-incrementing one.

---

### User Story 2 - Wrong input is refused, not guessed (Priority: P1)

**Why this priority**: A silently wrong branch or spec directory is worse than a
stop, because it is noticed only at the pull request.

**Independent Test**: The branch step refuses an unknown type, a non-numeric or
zero issue, an existing branch, and an issue that already has a spec directory.

**Acceptance Scenarios**:

1. **Given** type `feature` (not in the list), **When** the branch step runs,
   **Then** it exits non-zero and names the allowed types.
2. **Given** `specs/004-…` exists, **When** the branch step runs for issue 4,
   **Then** it exits non-zero and names the existing directory.
3. **Given** the branch already exists, **When** the branch step runs, **Then** it
   exits non-zero without switching branches.

---

### User Story 3 - Spec Kit stays pinned and unforked (Priority: P1)

**Why this priority**: Constitution IV; the drift test must stay meaningful.

**Independent Test**: After the change, `check_speckit_drift.py` (online) passes,
and files added by the chosen mechanism are either installed by Spec Kit's own
commands or owned by core and checked.

**Acceptance Scenarios**:

1. **Given** the change, **When** the drift test runs online, **Then** it passes.
2. **Given** a hand edit of an installed copy of a core-owned file, **When** CI
   runs, **Then** a check fails and names the file.

### Edge Cases

- The short name contains capitals, spaces or punctuation: it is cleaned to
  `a-z0-9-`.
- Issue numbers above 999: the spec directory keeps all digits (`specs/1234-…`),
  sorting by number is lost only beyond 999.
- No `develop` locally (fresh clone): the step stops and says so.
- Uncommitted changes when the branch is created: git carries them over or
  refuses, as `git switch` does.
- A feature without an issue (bootstrap): out of scope; the constitution requires
  an issue.

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: The PoC MUST record what the pinned Spec Kit's `git` extension offers
  for branch names and numbering, with commands and outputs as evidence.
- **FR-002**: Starting a feature MUST produce the branch `<type>/<issue>-<slug>` and
  the spec directory `specs/<issue, 3 digits>-<slug>` from an issue number, a type
  and a short name.
- **FR-003**: The branch step MUST refuse unknown types, invalid issue numbers, an
  existing branch and an existing spec directory for the same issue.
- **FR-004**: The mechanism MUST use only supported Spec Kit primitives and MUST
  keep the drift test passing; files it adds MUST be covered by a check.
- **FR-005**: The decision MUST be a new ADR with status `proposed` and the
  maintainer's answer recorded; the agent never sets the status.
- **FR-006**: `docs/` (structure, tech, roadmap, ADR index, requirements) and
  `AGENTS.md` MUST describe the result in the same pull request.

### Key Entities

- **Work branch**: `<type>/<issue>-<slug>`, based on `develop` (`hotfix`: `main`).
- **Spec directory**: `specs/<issue, 3 digits>-<slug>`; `.specify/feature.json`
  points at it (machine-local).
- **Issue**: the GitHub issue whose number names both.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: 100 % of features started after the change get a branch and spec
  directory whose number equals the issue number.
- **SC-002**: Every refused input in User Story 2 exits non-zero with a message
  naming the problem (automated test).
- **SC-003**: The drift test passes online on the pull request.
- **SC-004**: Starting a feature needs no hand-typed git command.

## Assumptions

- The issue exists before the feature starts; the branch step does not query
  GitHub (works offline).
- Bash scripts only (`script: sh` in the lock); PowerShell is out of scope.
- One feature per issue; a second feature for the same issue needs a new issue.
