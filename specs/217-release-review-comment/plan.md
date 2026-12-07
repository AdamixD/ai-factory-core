# Implementation Plan: Review comment on a release pull request

**Branch**: `fix/217-release-review-comment` | **Date**: 2026-12-06 | **Spec**: [spec.md](spec.md)

## Summary

Give `review_summary.py` the target branch, as `check_review_record.py` already has it, and
render one short comment for any target other than `develop`.

## Constitution Check

| Principle | Result |
|---|---|
| I. Spec Kit path | Pass – full path (defect, `fix/`) |
| II. `docs/` living state | Pass – `docs/tech.md` describes the comment on a pull request into `main` |
| III. Stable IDs | Pass – no new ID; FR-30, ADR-0041 |

## Design

1. `scripts/tests/test_review_summary.py`: `test_release_pull_request_into_main` – a range that
   adds two spec directories with records, rendered with `--target-branch main`, gives exactly
   the marker, the title, the maintainer's line and the footer; with `develop` the gate line is
   still there. Red first (the option does not exist).
2. `scripts/ci/review_summary.py`: `--target-branch` (default `record.CHECKED_TARGET`); for
   `main`, `render()` returns the marker, the title, the maintainer's line and the footer before
   reading any spec directory (review round 1: no untested branch for other targets, which the
   train never merges into).
3. `.github/workflows/review.yml` and `stacks/common/managed/review.yml`: `--target-branch
   "$BASE_REF"` in `Review summary`, like `Review record`.
4. `docs/tech.md` (`Review summary`); roadmap: US-12 (#198, merged in #230) done.
