# Implementation Plan: Review rounds on the delta, deferred findings, a strict review gate and a review comment

**Branch**: `feat/91-review-gate-and-comment` | **Date**: 2026-12-02 | **Spec**: [spec.md](spec.md)

## Summary

ADR-0041 in code, in the order the issue sets: first the gate (`check_review_record.py`),
then the review comment and its workflow, then the skills and their evals, then the
documents and FR-25 (CR-001). Standard library Python, one new workflow, no new dependency.

## Technical Context

- Python 3 standard library (the checks are managed files run with the runner's `python3`).
- GitHub Actions: `pull_request` with `edited` for the lean path; `gh api` on the runner
  for the comment (`GH_TOKEN` from `github.token`).
- `uv run generator/factory_sync.py` for the generated `.claude/` copies.

## Constitution Check

| Principle | Result |
|---|---|
| I. Spec Kit path | Pass – full path, this directory |
| III. Stable identifiers | Pass – FR-25 and CR-001 new, FR-19 kept until the maintainer accepts CR-001 |
| VI. Contracts | Not affected |
| VII. Decisions | Pass – ADR-0041 accepted; the delta reviewer judging P2/P3 (#92 R3-1) is a detail of the skill, settled in Clarifications |
| VIII. English | Pass; override and escalation reasons stay verbatim (ADR-0037) |

## Design

1. **Gate** (`scripts/ci/check_review_record.py`): parse all rounds (`Round` with the named
   lines `Axes`, `Reviewers`, `Verdict`, `Escalated`), then the rules of ADR-0041 "Gate",
   each with its own message. `fixed in` is checked with git: the commit exists, is an
   ancestor of HEAD, comes after the round's SHA and changes a file other than the record.
   File classes come from `.factory/file-classes.json` at HEAD; `**` crosses directories.
   The lean path reads `PR_BODY`. `last_round`, `open_blocking` and `commits_after` keep
   their signatures (used by `scripts/factory_status.py`).
2. **Workflow** `.github/workflows/review.yml` (and `stacks/common/managed/review.yml`):
   job `Review record` moves here from `ci.yml`. It runs on `opened`, `synchronize`,
   `reopened` and `edited`, so an edited description re-runs only this workflow. Job
   `Review summary` needs it and runs `if: always()` for same-repository heads. It has
   `pull-requests: write`, and the workflow default stays `contents: read`.
3. **Comment** (`scripts/ci/review_summary.py`): a pure render (marker, title, gate line,
   record link at the head SHA, per-axis table from the last round, its findings, earlier
   rounds in `<details>`, advisory footer), then `gh api` lists the issue comments and
   edits the one starting with the marker, or creates it.
4. **Skills**:
   - `af-code-review`: "Rounds" section; step 1 finds the previous round; step 5 passes
     the previous findings; step 7 writes `fixed in` / `carried:` and the new lines.
   - `af-reviewer`: returns `<ID>: fixed | still open`.
   - `af-pr`: deferral issue (`gh issue create --type Task`), the lean `Review:` line,
     `PR_BODY` for the local check.
   - Fixture states `delta`, `round3`, `remarks`; evals for both skills.
5. **Documents**: `docs/tech.md`, `docs/structure.md`, the product template's `AGENTS.md`
   and `docs/tech.md`; FR-25 with CR-001 (`af-requirements`).

## Risks

- Open pull requests with a full path fail the stricter gate until their record gains the
  `Reviewers:` line and the new statuses (Clarifications: accepted, one record commit).
- `edited` also fires on title changes; the workflow is short.
