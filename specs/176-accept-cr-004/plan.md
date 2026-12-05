# Implementation Plan: Accept CR-004 and FR-30, deprecate FR-25

**Branch**: `chore/176-accept-cr-004` | **Date**: 2026-12-05 | **Spec**: [spec.md](spec.md)

## Summary

Record the maintainer's acceptance (af-requirements step 6: a change request is one
decision): CR-004 `accepted`, FR-25 `deprecated (→ FR-30)`, FR-30 `accepted`. Move every
citation of FR-25 outside `docs/` and `specs/` to FR-30 (spec 102), and the living
descriptions in `docs/` with them.

## Constitution Check

| Principle | Result |
|---|---|
| I. Spec Kit path | Pass – full path (citations outside `docs/` change) |
| III. Stable IDs | Pass – no new ID; FR-25 stays taken |
| VIII. English | Pass (the maintainer's Polish words quoted as data) |

## Design

1. Statuses in `docs/requirements/changes.md` and `requirements.md`.
2. `git grep FR-25` outside `docs/` and `specs/` → FR-30 (skills, AGENTS.md, workflows,
   scripts and their tests, `stacks/common/managed/review.yml`, an `af-factory` eval);
   `uv run generator/factory_sync.py` for the generated copies.
3. `docs/tech.md`, `docs/structure.md`, `docs/GLOSSARY.md`: FR-25 → FR-30 where they describe
   the current state.
4. Checks: `check_doc_ids.py`, `test_deprecated_citations.py`, `factory_sync --check`, the
   script tests.
