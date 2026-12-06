# Feature Specification: Review comment on a release pull request

**Feature Branch**: `fix/217-release-review-comment`

**Created**: 2026-12-06

**Status**: Draft

**Input**: Issue #217 (type Bug, fix). Defect of FR-30 (ADR-0041): the review comment of a
release pull request `develop → main` renders one section per spec directory of the release and
reports "gate passed" for a gate that skipped.

## Clarifications

### Session 2026-12-06 (triage of #217 and the maintainer's decision, handed over by the coordinator)

- Q: Is this a defect or a requirements change? → A: Defect: FR-30 requires one review comment
  rendered from the record; a pull request into `main` has no record (FR-30 and ADR-0041 require
  one only into `develop`), yet `review_summary.py` renders every feature record of the release
  diff (40 sections, 38 266 characters on #215) with "gate passed".
- Q: fix or hotfix? → A: fix from `develop`; the next release brings it to `main`.
- Q: What does the comment on a release pull request say? → A: one short line, "Release pull
  request into main: no review round; each change was reviewed in its own pull request into
  develop.", plus the advisory footer, without "gate passed" (maintainer).

## User Scenarios & Testing *(mandatory)*

### User Story 1 - A release pull request gets one short comment (Priority: P1)

**Why this priority**: the comment on every release pull request is wrong today.

**Independent Test**: `scripts/tests/test_review_summary.py` `test_release_pull_request_into_main`.

**Acceptance Scenarios**:

1. **Given** a release-shaped range that adds spec directories with review records, **When**
   `review_summary.py --target-branch main` renders the comment, **Then** it is the marker, the
   title, the line above and the footer, with no gate line and no section per spec directory.
2. **Given** the same range with `--target-branch develop` (the default), **When** it renders,
   **Then** the comment is unchanged (sections from the records, the gate line).

### Edge Cases

- A pull request into another branch than `develop` or `main` cannot pass the merge train
  (ADR-0002) and `review.yml` does not run for it; the script renders it like `develop`.
- The `Review summary` job runs for pull requests into `develop` and `main` (`review.yml`); it
  passes the base branch as the target, like `Review record`.

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: `scripts/ci/review_summary.py` MUST take `--target-branch` (default `develop`) and,
  for `main`, render only the short comment (FR-30).
- **FR-002**: `.github/workflows/review.yml` MUST pass `--target-branch "$BASE_REF"` to
  `review_summary.py`.
- **FR-003**: `docs/tech.md` MUST describe the comment on a pull request into `main`.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: `test_release_pull_request_into_main` fails on the code before the fix and passes
  after it; the other tests of `scripts/tests/` pass.

## Assumptions

- Cause: `render()` (`scripts/ci/review_summary.py`) takes the spec directories of
  `merge-base(base, head)..head` with no target-branch rule, and `review.yml` passes no target.
- The managed product copy `stacks/common/managed/review.yml` gets the same argument when it calls
  `review_summary.py` (products' release pull requests have the same defect).

## Sources *(mandatory)*

| Source | Reference | Used for |
|---|---|---|
| Issue #217 | reproduction on #215 (`review_summary.py --base d46bfda^1 --head d46bfda^2`) | the defect and the expected result |
| Maintainer | decision on the comment's text, 2026-12-06 (handover of the coordinator session) | FR-001 wording |
| FR-30, ADR-0041 | `docs/requirements/requirements.md`, `docs/adr/` | the requirement |
