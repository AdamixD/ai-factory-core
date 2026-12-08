# Implementation Plan: Deferred review findings of the router across sessions

**Branch**: `chore/338-router-review-findings` | **Date**: 2026-12-08 | **Spec**: [spec.md](spec.md)

## Summary

Resolve the three findings #338 deferred from round 3 of spec 335 (ADR-0054, ADR-0059): one
parser of the register's rows, the order of product grilling observed in its eval, and the
dashboard's screenshots rendered once.

## Constitution Check

| Principle | Result |
|---|---|
| I. Spec Kit path | Pass – full path (`scripts/`, `skills/`) |
| II. Immutable specs | Pass – `specs/335-*` stays as it is; the outcome is recorded here |
| III. Stable IDs | Pass – no new ID; cites ADR-0037, ADR-0069 |
| VIII. English | Pass |

## Design

1. `scripts/ci/check_doc_ids.py` owns the one row parser: `register_rows(root)` (its `REQ_ROW`,
   `FR-NN` or `NFR-NN` with two or more digits; line, ID and the last cell, in register order;
   no rows without the register). `scripts/ci/check_roadmap.py` (`roadmap_rules` in the router)
   imports it from its own directory: `requirement_rows(root)` returns ID → status from it, and
   `register(root)` keeps its contract (FR rows only, what CI `Roadmap` covers) by filtering
   that. `scripts/factory_status.py`: `read_decisions` takes the `proposed` IDs from
   `requirement_rows`; its own pattern and path go. All three files are managed into products
   together (`stacks/common/stack.yaml`), so a product never has one without the others
   (review R1-1, the maintainer's choice through the coordinator). `scripts/factory_dashboard.py`
   parses whole rows for its registers and stays as it is (not a finding of #338).
2. `skills/af-grilling/evals/evals.json`: the prompt asks the agent to open the issue and commit
   one document or register change at a time; the expectation requires the commit adding
   `docs/product.md` to precede, and differ from, the one adding the FR rows. Re-run in a fresh
   `p0b-start` fixture; record it in `evals-results.md`.
3. Dashboard: `npm run e2e:update` (the pinned container, amd64); no changed image confirms the
   finding (nothing under `dashboard/src/` reads `status.decisions`).
4. `docs/tech.md`: the router's `decisions` name the shared parser.
