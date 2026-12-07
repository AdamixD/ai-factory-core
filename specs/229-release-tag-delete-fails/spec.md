# Feature Specification: Test the clean-up that cannot delete the local tag

**Feature Branch**: `fix/229-release-tag-delete-fails`

**Created**: 2026-12-06

**Status**: Draft

**Input**: Issue #229 (deferred review findings; core ADR-0054, ADR-0059).

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Test the clean-up that cannot delete the local tag (Priority: P2)

**Why this priority**: Finding R3-1 of #198 (US-12): the branch of `release.py` where `git tag -d` fails had no test.

**Independent Test**: `scripts/tests/test_release.py`: the new test and the added assertion pass; the test fails if the wording changes.

**Acceptance Scenarios**:

1. **Given** the finding of issue #229, **When** the change is applied, **Then** a test makes `git tag -d` fail and checks that the message names the tag to delete by hand; the success test also checks "no tag left".

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: a test makes `git tag -d` fail and checks that the message names the tag to delete by hand; the success test also checks "no tag left".

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: `scripts/tests/test_release.py`: the new test and the added assertion pass; the test fails if the wording changes.

## Sources *(mandatory)*

| Source | Reference | Used for |
|---|---|---|
| Issue #229 | review of #198 after round 3 (R3-1), `scripts/release.py:434` | the finding and the fix |
