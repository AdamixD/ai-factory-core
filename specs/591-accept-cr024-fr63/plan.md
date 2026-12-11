# Implementation Plan: Accept CR-024 and FR-63, deprecate FR-58

**Branch**: `chore/591-accept-cr024-fr63` | **Date**: 2026-12-11 | **Spec**: [spec.md](spec.md)

## Summary

Record the maintainer's acceptance (`af-requirements`: a change request is one decision) and move
every current citation of FR-58 to FR-63, as spec 538 did for FR-04 and FR-22.

## Technical Context

Records only: Markdown registers, the roadmap table, comments and docstrings. No language, dependency
or behaviour changes; nothing to research (no `research.md`, `data-model.md`, `contracts/` or
`quickstart.md`: the checks of SC-001 are the validation).

## Constitution Check

| Principle | Result |
|---|---|
| I. Spec Kit path | Pass – full path (citations outside `docs/` change) |
| III. Stable IDs | Pass – no new FR, CR or ADR ID; FR-58 stays taken as `deprecated (→ FR-63)` |
| V. One source | Pass – no generated file is edited by hand; `factory_sync --check` confirms none cites FR-58 |
| VIII. English | Pass (the maintainer's Polish words quoted as data) |

## Design

1. `docs/requirements/changes.md`: CR-024 `accepted`, its Source gains "accepted by the maintainer
   2026-12-11" (as CR-021). `docs/requirements/requirements.md`: FR-58 `deprecated (→ FR-63)`;
   FR-63 `accepted`, its Source gains "accepted by the maintainer 2026-12-11". FR-63 is not
   `implemented`: its last clause waits for T-69 (#469, ADR-0076).
2. FR-58 → FR-63 on the citing lines only: `.github/workflows/ci.yml` (a comment and two step
   names of the init smoke), the docstrings of `generator/factory/profile.py` and
   `generator/tests/test_copilot.py`. None is a generated or managed copy (`managed-copies:` names
   only `tracker-sync.yml` and `review.yml`), so `factory_sync --check` only confirms.
3. `docs/roadmap.md`: FR-58 → FR-63 in the FR column of E6, T-63, T-64, US-42, US-43, T-65, T-66
   and T-69; US-44's `FR-58, FR-63` becomes `FR-63`. Other columns keep FR-58 as history.
4. The living docs: FR-58 → FR-63 in `docs/tech.md` (the agent tools bullet; the session-start
   heading keeps FR-63 once, nothing links to its anchor), `docs/product.md` (the non-goal) and
   `docs/runbooks/copilot-harness-test.md` (T-64's requirement). ADRs keep FR-58 in their
   history. `docs/tech.md` is also changed by T-66 (#466), in other hunks.
5. Checks: `check_doc_ids.py --base origin/develop`, `check_roadmap.py`,
   `test_deprecated_citations.py`, the unit tests of `scripts/tests` and `generator/tests`,
   `factory_sync --check`.

## Project Structure

```text
specs/591-accept-cr024-fr63/   spec.md, plan.md, tasks.md, review.md, checklists/
docs/requirements/             changes.md, requirements.md
docs/roadmap.md
docs/tech.md, docs/product.md, docs/runbooks/copilot-harness-test.md
.github/workflows/ci.yml
generator/factory/profile.py
generator/tests/test_copilot.py
```

## Complexity Tracking

None.
