# Feature Specification: Neutral domain in the data model format examples

**Feature Branch**: `chore/87-neutral-data-model-example`

**Created**: 2026-12-02

**Status**: Draft

**Input**: Issue #87. Both examples in `skills/af-derive-model/references/data-model-format.md`
use the domain of formula-maker, a pilot product (raw materials with `inci_name` as `UK`,
formula lines under phases, pricing-service pricing a formula). A product agent at P3 reads
this reference and can copy the example's answers instead of deriving them; for formula-maker
the copied answer (a unique INCI name) is wrong. Cites FR-16; ADR-0025, ADR-0038.

## Clarifications

### Session 2026-12-02 (maintainer, task brief)

- Q: What changes? → A: Only the examples: a neutral domain unrelated to the pilot products
  (formula-maker, blade-maker, report-service). The format stays; format changes are F1.17
  (ADR-0038).
- Q: Which domain? → A: Book lending (books, copies, members, loans) for the tables example and
  a late-fee service, which stores nothing, for the computed values example.

## User Scenarios & Testing *(mandatory)*

### User Story 1 - The reference shows the format, not a pilot's answer (Priority: P1)

An agent deriving the data model of a pilot product reads `data-model-format.md` and finds no
entity, column, key or relationship of that product's domain.

**Independent Test**: `grep -Ei "formula|inci|raw material|phase|pricing" skills/af-derive-model/references/data-model-format.md` finds nothing.

**Acceptance Scenarios**:

1. **Given** the reference, **When** it is read, **Then** the tables example is a book-lending
   model and the computed values example a late-fee service.
2. **Given** the reference, **When** both examples are read, **Then** they still show every part
   the rules describe: an `erDiagram` with cardinalities and verb phrases, a table section with
   `PK`, `FK → <table>.<column>` and `UK` keys, constraints, a status `enum` for a lifecycle,
   every Origin kind, `No stored entities`, `Computed from` and a field table referencing another
   product.

### Edge Cases

- Evals of core skills keep the formula-maker fixture: they are not distributed to products
  (`generator/factory/skills.py`, `NOT_DISTRIBUTED`).
- `af-derive-model` has scope `kind:product`, so core's `.claude/skills/` has no copy; no
  generated file changes.

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: Both examples in `data-model-format.md` MUST use a domain unrelated to the pilot
  products; the rules and tables of the format MUST NOT change.
- **FR-002**: The rule on concepts owned by another product MUST use the same neutral domain.

## Success Criteria *(mandatory)*

- **SC-001**: The grep of US1 finds nothing; every check in `AGENTS.md` passes.
- **SC-002**: Review (`af-code-review`) finds every part of the format still illustrated.

## Assumptions

- Other references that mention formulas (`af-grilling`, `af-roadmap`, `af-prototype`,
  `af-requirements`, policies) are out of scope; the maintainer decides on them separately.

## Sources *(mandatory)*

| Source | Version / date | Used for |
|---|---|---|
| Issue #87 | 2026-12-02 | scope |
| ADR-0038 | accepted 2026-12-02 | format changes stay out of scope |
