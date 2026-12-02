# Implementation Plan: Cite FR-25 instead of the deprecated FR-19 outside docs/

**Branch**: `chore/102-cite-fr-25` | **Date**: 2026-12-02 | **Spec**: [spec.md](spec.md)

## Summary

A standard-library test takes the deprecated rows of the requirements register and fails on
their IDs in tracked files outside `docs/` and `specs/`; the fix replaces FR-19 with FR-25 in
the locations of #102 and regenerates the skill copies.

## Constitution Check

| Principle | Result |
|---|---|
| I. Spec Kit path | Pass – full path (files outside `docs/`) |
| VII. Decisions | Pass – no new decision; CR-001 is accepted |
| VIII. English | Pass |

## Design

- `scripts/tests/test_deprecated_citations.py`: `deprecated(register)` maps each `FR-NN` or
  `NFR-NN` row whose status is `deprecated (→ X)` to X; `violations(text, deprecated)`
  returns `line: ID is deprecated (→ X)` for whole-word matches; the scan covers
  `git ls-files` outside `docs/` and `specs/` with a text suffix, and reports `path:line`.
  Files that reach products or hold product fixtures (`skills/`, `agents/`, `.claude/`,
  `stacks/`, any `tests/` or `evals/` directory) use bare IDs for a product's records (the
  example IDs), so there `core <ID>` counts, and a bare ID only on the lines where core
  speaks for itself: the Python module docstring and `#` comment lines of `scripts/`,
  `generator/` and `stacks/<stack>/managed/`; elsewhere every bare ID counts.
  Its own unit cases use IDs that are not in the register.
- `scripts/tests/test_core_citations.py` uses FR-21 (deprecated, → FR-27) as sample text:
  switch it to FR-27, so the guard needs no exceptions.
- Replace FR-19 with FR-25 (`core FR-25` in skills, the eval and the managed workflow's
  comment, which reach products, with `core` on its ADRs too) in `AGENTS.md`, `skills/af-code-review/SKILL.md`,
  `skills/af-pr/SKILL.md`, `skills/af-factory/evals/evals.json`, `.github/workflows/ci.yml`,
  `.github/workflows/review.yml`, `stacks/common/managed/review.yml`,
  `scripts/ci/check_review_record.py`, `scripts/merge-pr.sh`, `scripts/squash_body.py`,
  `scripts/tests/test_check_review_record.py`, `scripts/tests/test_merge_pr_body.sh`; then
  `uv run generator/factory_sync.py`.
- `docs/requirements/requirements.md`: the deprecation rule names the move and the test.
