# Feature Specification: Commit message check

**Feature Branch**: `chore/16-commit-message-check`

**Created**: 2026-11-29

**Status**: Implemented

**Input**: Issue #16, roadmap F1.8: "commitlint (Conventional Commits with the issue
number `#nr`, e.g. `feat: #12 add router`, plus `Co-Authored-By` when an agent
contributed) and semantic-release on `main` in CI."

## Clarifications

### Session 2026-11-29 (maintainer)

- Q: npm commitlint or a standard-library Python check? → A: Python, in
  `scripts/ci/` like the other checks; no Node in core.
- Q: Check `Co-Authored-By`? → A: No. Whether an agent contributed cannot be read
  from a commit; the trailer stays a convention (constitution VIII).
- Q: semantic-release on `main` now? → A: Deferred: no releases or tags yet,
  versioning depends on the distribution decision, and a bot pushing to `main`
  breaks protection by convention (ADR-0002).
- Recorded as ADR-0018 (proposed), superseding ADR-0009 (migrated from vault
  ADR-0012), whose confirmation named commitlint.

## User Scenarios & Testing *(mandatory)*

### User Story 1 - A badly named pull request is stopped before merge (Priority: P1)

The merge train squashes a pull request into `develop` with the subject
`<title> (#<pr>)`, so a title without a type or issue number lands in history.
CI fails the `Commit messages` check and names the title; the train refuses to
merge a red head.

**Independent Test**: `bash scripts/tests/test_check_commits.sh`.

**Acceptance Scenarios**:

1. **Given** the title `feat: #12 add router`, **When** CI runs, **Then** the check
   passes.
2. **Given** the title `feat: add router`, `feature: #12 …` or `hotfix: #12 …`,
   **When** CI runs, **Then** the check fails and names the title and the format.

### User Story 2 - Branch commits follow the same format (Priority: P2)

**Acceptance Scenarios**:

1. **Given** a commit `wip` between the base and the head, **When** CI runs,
   **Then** the check fails and names the commit.
2. **Given** a merge commit from the merge train's branch update, **When** CI
   runs, **Then** it is skipped.

## Requirements *(mandatory)*

- **FR-001**: CI MUST check the pull request title and every non-merge commit
  subject between the base and the head against
  `<type>[(scope)][!]: #<issue> <description>` (NFR-07).
- **FR-002**: The check MUST use the Python standard library only.
- **FR-003**: `docs/` and `AGENTS.md` MUST describe the check and what is not
  checked (`Co-Authored-By`, release versioning).

## Success Criteria *(mandatory)*

- **SC-001**: The test script passes in CI `Shell scripts`; the `Commit messages`
  job passes on this pull request.

## Assumptions

- Commit types are the Conventional Commits set (`build`, `chore`, `ci`, `docs`,
  `feat`, `fix`, `perf`, `refactor`, `revert`, `style`, `test`); branch types such
  as `spike`, `hotfix`, `sync` are not commit types.
- Commits already on `develop` are not rechecked.
