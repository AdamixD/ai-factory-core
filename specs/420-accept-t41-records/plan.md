# Implementation Plan: Accept ADR-0076, CR-014, FR-47 and FR-48, deprecate FR-46

**Branch**: `chore/420-accept-t41-records` | **Date**: 2026-12-09 | **Spec**: [spec.md](spec.md)

## Summary

Record the maintainer's acceptance (`af-adr`; `af-requirements` step 6: a change request is one
decision, and a row accepted after its implementation becomes `implemented`), move every current
citation of FR-46 to FR-48 and add T-51 to the roadmap, as spec 351 did for CR-010.

## Constitution Check

| Principle | Result |
|---|---|
| I. Spec Kit path | Pass – full path (citations outside `docs/` change) |
| III. Stable IDs | Pass – no new FR, CR or ADR ID; FR-46 stays taken |
| VIII. English | Pass (the maintainer's Polish words quoted as data) |

## Design

1. ADR-0076 (frontmatter, "More Information"), its index row, CR-014 in `changes.md` (status and
   the ADR's acceptance in its Source), FR-46, FR-47 and FR-48 in `requirements.md`.
2. FR-46 → FR-48 on the citing lines only: `AGENTS.md`, `.github/workflows/ci.yml` and
   `review.yml`, `scripts/merge-pr.sh`, `scripts/squash_body.py`, `scripts/ci/check_review_record.py`,
   `scripts/ci/review_summary.py`, three script tests, `skills/af-code-review` and `skills/af-pr`,
   an `af-factory` eval, `stacks/common/managed/review.yml`; `uv run generator/factory_sync.py`
   for the generated copies.
3. `docs/tech.md`, `docs/structure.md`, `docs/GLOSSARY.md`: FR-46 → FR-48.
4. `docs/roadmap.md`: T-51 `done`, and FR-46 → FR-48 in the FR column of E1, E3, US-06, US-07,
   T-23, T-36 and T-38.
5. Checks: `check_doc_ids.py`, `check_roadmap.py`, `check_consistency.py`, `factory_sync --check`,
   the script and generator tests.
