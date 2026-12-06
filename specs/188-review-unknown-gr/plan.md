# Implementation Plan: CI `Review record` rejects unknown `GR-` IDs in Cites

**Branch**: `feat/188-review-unknown-gr` | **Date**: 2026-12-06 | **Spec**: [spec.md](spec.md)

## Summary

Read the `Cites` column of every findings table the check already reads, and reject each
`GR-<DOM>-NNN` that the policies at the head do not define (ADR-0058).

## Constitution Check

| Principle | Result |
|---|---|
| I. Spec Kit path | Pass – full path (`scripts/ci/`) |
| III. Stable IDs | Pass – no new ID; cites ADR-0058, FR-30 |
| VI. Guardrails | Pass – no rule changes; citations of rules are checked by ID |
| VIII. English | Pass (the maintainer's answers recorded in English) |

## Design

1. `scripts/ci/check_review_record.py` (standard library only, shipped to products):
   `RULE_ID` matches `GR-[A-Z]{2,5}-\d{3}` as a whole word, as `generator/factory/policies.py`.
   `cited_rules(body)` – the IDs of the `Cites` column of a body's findings table (no column, no
   IDs), with the finding ID of each row. `known_rules(head)` – `(source, IDs)`: the `### GR-…`
   headings of `policies/*/POLICY.md` at the head when `policies/` exists, else of
   `.factory/policies.md`, else `None`; read once, lazily, only when an ID is cited.
2. `round_problems` checks every round; `check_lean` checks the description's table whatever the
   verdict. Problem text: `<where>: <finding>: Cites <ID>, which no rule of <source> defines
   (ADR-0058)`; without a source: `… no policies at the head (policies/ or
   .factory/policies.md); run factory sync`.
3. Tests in `scripts/tests/test_check_review_record.py`: core `policies/` – GR-ERR-999 fails,
   GR-ERR-001 passes, several values in one cell, an earlier round; product index – listed passes,
   unlisted fails; lean table; no source fails only when a `GR-` ID is cited.
4. Docs: the checker's docstring, `docs/tech.md` (CI `Review record`), `review-record.md`
   (Rules), `docs/roadmap.md` US-07 done.
