# Implementation Plan: Neutral domain in the data model format examples

**Branch**: `chore/87-neutral-data-model-example` | **Date**: 2026-12-02 | **Spec**: [spec.md](spec.md)

## Summary

Two Markdown examples and one rule's example in `skills/af-derive-model/references/data-model-format.md`
move from the formula-maker domain to book lending and a late-fee service. No code, no new ADR or FR.

## Technical Context

Markdown only. `af-derive-model` is `kind:product`: no generated copy in core, and its evals
are not distributed (`generator/factory/skills.py`).

## Constitution Check

| Principle | Result |
|---|---|
| I. Spec Kit path | Pass – full path (change outside `docs/`) |
| III. Stable identifiers | Pass – no new IDs |
| VIII. English | Pass |

## Design

1. Tables example `# Data model – book-lending`: `BOOK`, `COPY`, `MEMBER`, `LOAN` in the
   diagram; table section `copy` with `PK`, `FK → book.id`, `UK` barcode with a pattern
   constraint, a lifecycle `status` enum; Origins from GLOSSARY, FR, source and prototype file.
2. Computed values example `# Data model – late-fee-service`: `No stored entities`, section
   `late_fee` computed from book-lending's loan (by `loan_id`) and a tariff source.
3. The rule on concepts owned by another product cites the loan and `book-lending contract`.
