# Implementation Plan: Test the clean-up that cannot delete the local tag

**Branch**: `fix/229-release-tag-delete-fails` | **Date**: 2026-12-06 | **Spec**: [spec.md](spec.md)

## Summary

Finding R3-1 of #198 (US-12): the branch of `release.py` where `git tag -d` fails had no test.

## Constitution Check

| Principle | Result |
|---|---|
| I. Spec Kit path | Pass – full path (`fix/`) |
| II. `docs/` living state | Pass – no behaviour change that `docs/` describes |
| III. Stable IDs | Pass – no new ID |

## Design

1. A `git` wrapper first on PATH refuses `tag -d` and passes the rest through (quoted real path). 2. A rejected push (pre-receive hook) then leaves the tag; the test checks the wording, the tag and the deleted draft.
