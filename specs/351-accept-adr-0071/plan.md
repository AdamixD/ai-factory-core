# Implementation Plan: Accept ADR-0071, CR-010 and FR-43, deprecate FR-30

**Branch**: `chore/351-accept-adr-0071` | **Date**: 2026-12-08 | **Spec**: [spec.md](spec.md)

## Summary

Record the maintainer's acceptance (`af-adr`; `af-requirements` step 6: a change request is one
decision), move every current citation of FR-30 to FR-43 and refresh the roadmap, as spec 176 did
for CR-004.

## Constitution Check

| Principle | Result |
|---|---|
| I. Spec Kit path | Pass – full path (citations outside `docs/` change) |
| III. Stable IDs | Pass – no new FR, CR or ADR ID; FR-30 stays taken |
| VIII. English | Pass (the maintainer's Polish words quoted as data) |

## Design

1. ADR-0071 (frontmatter, "More Information"), its index row, CR-010 in `changes.md`, FR-30 and
   FR-43 in `requirements.md`.
2. FR-30 → FR-43 on the citing lines only: `AGENTS.md`, `.github/workflows/ci.yml` and
   `review.yml`, `scripts/merge-pr.sh`, `scripts/squash_body.py`, `scripts/ci/check_review_record.py`,
   `scripts/ci/review_summary.py`, two script tests, `skills/af-code-review` and `skills/af-pr`,
   an `af-factory` eval, `stacks/common/managed/review.yml`; `uv run generator/factory_sync.py`
   for the generated copies.
3. `docs/tech.md`, `docs/structure.md`, `docs/GLOSSARY.md`: FR-30 → FR-43.
4. `docs/roadmap.md`: T-36, the `done` states, and FR-30 → FR-43 in the FR column of E1, E3,
   US-06 and US-07 (CI `Roadmap` rejects a deprecated requirement).
5. Checks: `check_doc_ids.py`, `check_roadmap.py`, `factory_status.py --json`,
   `factory_sync --check`, the script tests.
