# Feature Specification: Must coverage lists files without git quirks

**Feature Branch**: `fix/245-must-coverage-git`

**Created**: 2026-12-06

**Status**: Draft

**Input**: Issue #245 (deferred review findings; core ADR-0054, ADR-0059).

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Must coverage lists files without git quirks (Priority: P2)

**Why this priority**: Findings R3-1 and R3-2 of the T-04 review (#167): a non-ASCII test path and a missing git binary give a false no-evidence or a crash.

**Independent Test**: `scripts/tests/test_check_must_coverage.py`: three new tests (non-ASCII path, no git binary, no `.git`) fail on develop and pass after the fix.

**Acceptance Scenarios**:

1. **Given** the finding of issue #245, **When** the change is applied, **Then** `check_must_coverage.py` lists files with `git ls-files -z` (NUL split), checks `.git` before calling git and falls back to every file when the git binary is missing.

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: `check_must_coverage.py` lists files with `git ls-files -z` (NUL split), checks `.git` before calling git and falls back to every file when the git binary is missing.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: `scripts/tests/test_check_must_coverage.py`: three new tests (non-ASCII path, no git binary, no `.git`) fail on develop and pass after the fix.

## Sources *(mandatory)*

| Source | Reference | Used for |
|---|---|---|
| Issue #245 | T-04 review of PR #240 (R3-1, R3-2), `scripts/ci/check_must_coverage.py` | the finding and the fix |
