# Feature Specification: Spec artefacts check

**Feature Branch**: `chore/23-spec-artifacts-check`

**Created**: 2026-11-29

**Status**: Implemented

**Input**: Issue #23, roadmap F1.4 (pull request 1 of 4): implement ADR-0019. A CI
check separates the lean path (documentation-only changes) from the full Spec Kit
path. The work also adds requirement NFR-08, a MINOR amendment of constitution I
and a pull request template with the lean record sections.

## Clarifications

### Session 2026-11-29 (maintainer, feature grilling)

- Q: A pull request changes files in a spec directory that already exists on the
  base (a closed feature)? → A: The check fails; specs are immutable history
  (constitution II). The new directory of the same pull request may change freely.
- Q: Which pull requests are out of scope? → A: Only pull requests into `develop`
  are checked. Pull requests into `main` (releases, the second half of a hotfix)
  and from `sync/core-*` branches are skipped. Pushes are not checked.
- Q: Requirement? → A: NFR-08, worded as in ADR-0019.

### Session 2026-11-29 (clarify)

- Q: Must the new spec directory's name match the issue number of the branch?
  → A: No. The core extension's script names it (NFR-06); this check verifies
  only that the directory is complete.

## User Scenarios & Testing *(mandatory)*

### User Story 1 - A behaviour change without specs is stopped (Priority: P1)

A contributor or an agent changes a script, a skill or CI and opens a pull request
without running Spec Kit. The check fails and says which paths need the full path
and which artefacts are missing. The merge train refuses a red head.

**Independent Test**: `bash scripts/tests/test_check_spec_artifacts.sh`.

**Acceptance Scenarios**:

1. **Given** a pull request that changes `scripts/x.sh` and adds no spec
   directory, **When** CI runs, **Then** the check fails and names `scripts/x.sh`.
2. **Given** a pull request that changes `scripts/x.sh` and adds
   `specs/030-x/` with `spec.md` and `tasks.md` only, **When** CI runs, **Then**
   the check fails and names the missing `plan.md`.
3. **Given** a pull request that changes `scripts/x.sh` and adds
   `specs/030-x/` with `spec.md`, `plan.md` and `tasks.md`, **When** CI runs,
   **Then** the check passes.
4. **Given** a pull request that adds two spec directories, **When** CI runs,
   **Then** the check fails.

### User Story 2 - A documentation-only change takes the lean path (Priority: P1)

A maintainer accepts an ADR or adds requirement rows. The pull request changes
only `docs/` and has no spec directory; the check passes.

**Acceptance Scenarios**:

1. **Given** a pull request that changes only `docs/adr/` and
   `docs/requirements/requirements.md`, **When** CI runs, **Then** the check
   passes and reports the lean path.

### User Story 3 - Spec history stays immutable (Priority: P2)

**Acceptance Scenarios**:

1. **Given** a pull request that edits `specs/016-commit-message-check/spec.md`
   (present on the base), **When** CI runs, **Then** the check fails and names
   the file.

### User Story 4 - Releases and syncs are not blocked (Priority: P2)

**Acceptance Scenarios**:

1. **Given** a pull request into `main`, **When** CI runs, **Then** the check is
   skipped.
2. **Given** a pull request from `sync/core-1.2.0` into `develop`, **When** CI
   runs, **Then** the check is skipped.

### Edge Cases

- A pull request changes nothing outside `docs/` and `specs/` but adds a spec
  directory (for example a full-path feature whose implementation is
  documentation): the new directory must still be complete.
- A deleted or renamed file counts as a change at its old and its new path.
- A path such as `docs-old/x` or `specsheet.md` is not under `docs/` or `specs/`.

## Requirements *(mandatory)*

- **FR-001**: CI MUST fail when a pull request into `develop` changes a path
  outside `docs/` and `specs/` and does not add exactly one new spec directory
  `specs/<name>/` containing `spec.md`, `plan.md` and `tasks.md` (NFR-08,
  ADR-0019).
- **FR-002**: CI MUST fail when a pull request adds more than one spec directory,
  or adds an incomplete one, whatever else it changes.
- **FR-003**: CI MUST fail when a pull request changes a file in a spec directory
  that exists on the base.
- **FR-004**: The check MUST be skipped for pull requests into `main` and from
  `sync/core-*` branches.
- **FR-005**: The failure message MUST name the offending paths and the missing
  artefacts, and point to ADR-0019.
- **FR-006**: The check MUST use the Python standard library only and run locally
  with the same arguments as in CI.
- **FR-007**: Constitution I MUST name the lean exception (MINOR, 1.1.0), and a
  pull request template MUST carry the lean record sections (what and why, IDs,
  decisions, how it was checked).
- **FR-008**: `docs/` and `AGENTS.md` MUST describe the check and the two paths;
  NFR-08 MUST be added to the register.

## Success Criteria *(mandatory)*

- **SC-001**: The test script covers every acceptance scenario above and passes in
  CI `Shell scripts`.
- **SC-002**: The new `Spec artefacts` job passes on this pull request (which adds
  a complete spec directory).
- **SC-003**: Run against the merge commits already on `develop`, the check gives
  the expected result: PR #22 passes as lean, PR #18 (`specs/016-*` without
  `plan.md`) would fail.

## Assumptions

- `AGENTS.md` stays hand-written until F2.3 (decision in F1.5, 2026-11-29), so this
  feature adds the lean rule and the new check to it; `CLAUDE.md` is not changed.
- The check compares the pull request head with its merge base on `develop`;
  merge commits from the merge train's branch update are therefore included
  transparently.
- Clarify and analyze leave no file; review checks that they ran (ADR-0019).
