# Implementation Plan: Accept CR-005 and FR-31, deprecate FR-26

**Branch**: `chore/208-accept-cr-005` | **Date**: 2026-12-05 | **Spec**: [spec.md](spec.md)

## Summary

Record the maintainer's acceptance (af-requirements step 6: a change request is one
decision): CR-005 `accepted`, FR-26 `deprecated (→ FR-31)`, FR-31 `accepted`. Move every
citation of FR-26 outside `docs/` and `specs/` to FR-31 (spec 102), and the living
descriptions in `docs/` with them.

## Constitution Check

| Principle | Result |
|---|---|
| I. Spec Kit path | Pass – full path (citations in `scripts/` change) |
| III. Stable IDs | Pass – no new ID; FR-26 stays taken |
| VIII. English | Pass (the maintainer's Polish words quoted as data) |

## Design

1. Statuses in `docs/requirements/changes.md` and `requirements.md`.
2. `git grep FR-26` outside `docs/` and `specs/` → FR-31: the docstrings of
   `scripts/ci/check_roadmap.py` and `scripts/tests/test_check_roadmap.py`;
   `uv run generator/factory_sync.py` (no generated copy cites FR-26).
3. `docs/roadmap.md`: E1 cites FR-31 instead of FR-26 (CI `Roadmap` rejects a deprecated FR);
   T-13 (#206, merged in #207) done; T-14 (#208) in progress under E2. `docs/tech.md`: the
   product skills row cites FR-31.
4. Checks: `check_doc_ids.py`, `check_roadmap.py`, `test_deprecated_citations.py`,
   `factory_sync --check`, the script tests.
