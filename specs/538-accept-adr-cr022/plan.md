# Implementation Plan: Accept ADR-0097 to ADR-0099, ADR-0101 and CR-022, deprecate FR-04 and FR-22

**Branch**: `chore/538-accept-adr-cr022` | **Date**: 2026-12-10 | **Spec**: [spec.md](spec.md)

## Summary

Record the maintainer's acceptance (`af-adr`; `af-requirements`: a change request is one decision)
and move every current citation of FR-04 and FR-22 to FR-59 and FR-60, as spec 420 did for FR-46.

## Constitution Check

| Principle | Result |
|---|---|
| I. Spec Kit path | Pass – full path (citations outside `docs/` change) |
| III. Stable IDs | Pass – no new FR, CR or ADR ID; FR-04 and FR-22 stay taken |
| VIII. English | Pass (the maintainer's Polish words quoted as data) |

## Design

1. The four ADRs' frontmatter and index rows; CR-022 in `changes.md` (status and its Source);
   FR-04, FR-22, FR-59, FR-60 and FR-61 in `requirements.md`.
2. FR-04 → FR-59 and FR-22 → FR-60 on the citing lines only: `.github/ISSUE_TEMPLATE/user-story.yml`,
   `.github/workflows/ci.yml` and `dashboard.yml` (step names), `dashboard/src/features/delivery/DeliveryPage.tsx`,
   `dashboard/src/lib/view.tsx`, `scripts/factory_dashboard.py`, `scripts/factory_status.py`,
   `scripts/tests/test_factory_status.py`, two comments of `scripts/tests/test_check_roadmap.py`,
   `skills/af-factory/references/status.md`; `uv run generator/factory_sync.py` for the generated copies.
3. `docs/roadmap.md`: FR-04 → FR-59 and FR-22 → FR-60 in the FR column of E1.
4. Checks: `check_doc_ids.py`, `check_roadmap.py`, `test_deprecated_citations.py`,
   `test_check_roadmap.py`, `factory_sync --check`.
