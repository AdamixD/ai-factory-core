# Implementation Plan: A release leaves develop green

**Branch**: `fix/290-release-merge-subject` | **Date**: 2026-12-07 | **Spec**: [spec.md](spec.md)

## Summary

The release mode of the merge train ran `gh pr update-branch`, which pushed a merge of `main` straight to `develop` (GR-GIT-004 failed, #290). It now never updates `develop` and checks instead that `main` adds nothing `develop` lacks (ADR-0066, proposed). `release.py publish` accepts GitHub's default merge subject, and the product sync token gets `workflows: write`.

## Constitution Check

| Principle | Result |
|---|---|
| I. Spec Kit path | Pass – full path (`fix/`, `scripts/`, `.github/`) |
| II. `docs/` living state | Pass – `docs/tech.md`, `docs/runbooks/release.md`, `docs/runbooks/sync-app.md`, ADR-0066 |
| III. Stable IDs | Pass – ADR-0066 (proposed) |

## Design

- `merge-pr.sh`: the remote lookup runs for every mode; `release_current` fetches `main` and `develop` and runs `scripts/ci/check_base_is_current.py`. In a release round with `behind > 0`: exit 0 → log and treat as not behind; otherwise exit 1. The `gh pr update-branch` call is gone. Dry run reports the same refusal.
- `release.py`: `publish` accepts `Merge pull request #<n> from <owner>/develop` as the subject of the release merge commit.
- `product-sync.yml`: `permission-workflows: write` on the per-product token; the workflow test counts four permissions.
- `scripts/ci/check_base_is_current.py` (stdlib, managed copy for products): ancestor → current; else for `develop → main` only, `git merge-tree --write-tree` equal to the head's tree → current; a conflict or other content → exit 1 with the back-merge way out; a git error (git < 2.38) → exit 2. CI `Base is current` in `.github/workflows/ci.yml` and `stacks/common/managed/ci.yml` calls it; the train calls it in a release round.
- GR-GIT-005 restated (`policies/git/POLICY.md` 0.1.3).
- Not changed: GR-GIT-004, squash into `develop`, the merge commit into `main`.
