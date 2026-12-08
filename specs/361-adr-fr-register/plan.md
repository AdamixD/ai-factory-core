# Implementation Plan: ADR and FR register – requirement statuses, CR-011, T-38's records and core's product description

**Branch**: `chore/361-adr-fr-register` | **Date**: 2026-12-08 | **Spec**: [spec.md](spec.md)

## Summary

Record the maintainer's decisions in the registers (`af-requirements` step 6, `af-adr`), replace
FR-03 and FR-10 through one change request, accept T-38's records with FR-43 replaced by FR-46,
move the citations of the three deprecated rows (text only, as spec 351 did for FR-30), and
rewrite core's `docs/product.md` in the product format.

## Constitution Check

| Principle | Result |
|---|---|
| I. Spec Kit path | Pass – full path (citations outside `docs/` change) |
| III. Stable IDs | Pass – FR-44, FR-45 and CR-011 reserved by the coordinator; FR-03, FR-10 and FR-43 stay taken |
| VIII. English | Pass (the maintainer's Polish words quoted as data) |

## Design

1. **Statuses (D4).** In `requirements.md`, FR-02, FR-04, FR-05, FR-06, FR-07, FR-12, FR-35, FR-36,
   FR-39, FR-40 and NFR-11 → `implemented`, FR-37 and FR-38 → `accepted` with CR-007, which added
   them, `accepted` in `changes.md`. Evidence on `develop`:

   | Row | Spec | Merged pull request |
   |---|---|---|
   | FR-02 | `specs/045-base-preset-react-bundle/` (and `speckit/bundles/` at `v0.2.0`) | #47 |
   | FR-04 | `specs/065-router-status-triage/` | #68 |
   | FR-05 | `specs/027-knowledge-skills/` (`af-grilling`), gate in `af-factory` (spec 065) | #28, #68 |
   | FR-06 | `specs/354-adr-fr-checks/` (`check_doc_ids.py`) | #358 |
   | FR-07 | `specs/199-sync-pr/` (ADR-0064) | #269 |
   | FR-12 | `specs/033-common-layer-init-intake/` (`af-intake`, `check_sources.py`) | #34 |
   | FR-35, FR-36 | `specs/193-stacks-building-blocks/` | #233 |
   | FR-39, FR-40, NFR-11 | `specs/195-fastapi-stack/` | #244 |
   | FR-44 | `specs/025-factory-sync-v0/`, `specs/052-agent-target/` | #26, #54 |
   | FR-45 | `specs/027-knowledge-skills/` (`af-handoff`) | #28 |
   | FR-46 | `specs/355-issue-types-plain-bot-comments/` | #359 |

2. **CR-011.** One row in `changes.md` (`change`, FR-03 → FR-44, FR-10 → FR-45, issue #361);
   FR-44 and FR-45 appended after FR-46; FR-03 and FR-10 `deprecated`. Citations: the docstring
   of `generator/factory/index.py` (FR-03 → FR-44), `skills/af-handoff/SKILL.md` (`core FR-10` →
   `core FR-45`), `docs/tech.md`, the roadmap FR columns of E1, E3, US-08, US-09 (FR-44) and E6
   (`–`, its FR is written at its grilling), and the placeholders of the issue forms
   (`.github/ISSUE_TEMPLATE/bug.yml`, `user-story.yml`: FR-03 → FR-44), in core and in the product
   template (`stacks/common/template/.github/ISSUE_TEMPLATE/`), which
   `scripts/tests/test_issue_forms.py` keeps equal. Fixture IDs stay (a product's own).
3. **T-38's records.** ADR-0072 frontmatter (`accepted`, decision date) and "More Information",
   its index row; CR-012 `accepted`; FR-46 `implemented`; FR-43 `deprecated (→ FR-46)`.
   GR-GIT-007 has no status of its own. FR-43 → FR-46 on the citing lines only: `AGENTS.md`,
   `.github/workflows/ci.yml` and `review.yml`, `stacks/common/managed/review.yml`,
   `scripts/merge-pr.sh`, `scripts/squash_body.py`, `scripts/ci/check_review_record.py`, script
   tests, `skills/af-code-review`, `skills/af-pr`, an `af-factory` eval; `docs/tech.md`,
   `docs/structure.md`, `docs/GLOSSARY.md`, the roadmap FR columns; `uv run
   generator/factory_sync.py` for the generated copies.
4. **`docs/product.md`** in the format of `skills/af-grilling/references/product-format.md`, from
   the maintainer's answer.
5. **Roadmap.** T-37 with #361 and `in-progress`; T-38 `done` (#359); T-24 `done` (#358).
6. **Confirmation and checks.** One card in this session lists every status change; then
   `check_doc_ids.py`, `check_roadmap.py`, `factory_status.py --json`, `factory_sync --check`
   and every suite.
