# Implementation Plan: Must coverage lists files without git quirks

**Branch**: `fix/245-must-coverage-git` | **Date**: 2026-12-06 | **Spec**: [spec.md](spec.md)

## Summary

Findings R3-1 and R3-2 of the T-04 review (#167): a non-ASCII test path and a missing git binary give a false no-evidence or a crash.

## Constitution Check

| Principle | Result |
|---|---|
| I. Spec Kit path | Pass – full path (`fix/`) |
| II. `docs/` living state | Pass – no behaviour change that `docs/` describes |
| III. Stable IDs | Pass – no new ID |

## Design

1. Tests first (red on develop). 2. `files_under`: `.git` check, `ls-files -z`, `os.fsdecode` of each NUL-separated entry, `FileNotFoundError` → every file.
