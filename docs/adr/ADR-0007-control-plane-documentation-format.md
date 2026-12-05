---
status: accepted
date: 2026-11-28
decision-date: 2026-11-28
deciders: Adam Dąbkowski
supersedes:
superseded-by:
---
# ADR-0007 Documentation format – ADRs and requirements as in control-plane

## Context and Problem Statement
The owner pointed to the `docs/` format of AdamixD/control-plane:
- MADR 4.0 ADRs in `docs/adr/ADR-NNNN-kebab.md`, frontmatter `status`, `date`,
  `decision-date`, `deciders`, `supersedes`, `superseded-by`, an index in
  `docs/adr/README.md`;
- a requirements register `docs/requirements/requirements.md` with FR and NFR
  tables: MoSCoW, Phase, Acceptance criterion, Source, Status (`proposed →
  accepted → implemented → verified`, or `deprecated (→ FR-NN)`), IDs never reused.

Which documentation format do AI Factory repositories use?

## Decision Drivers
- owner's requirement
- stable IDs instead of searching text (spec-kit#4164)
- cheap reads for agents
- handling requirement changes (add, modify, withdraw)

## Considered Options
1. control-plane format as is + EARS acceptance criteria + `product.md`, `tech.md`,
   `structure.md` (Kiro steering pattern) + `architecture.md` (C4 L1–L2,
   arc42-lite) + `GLOSSARY.md` + `roadmap.md`
2. control-plane format without additions
3. A PRD per feature

## Decision Outcome
Chosen option: "1".

| Element | Decision |
|---|---|
| ADR | MADR 4.0, `docs/adr/ADR-NNNN-kebab.md`, frontmatter `status`, `date`, `decision-date`, `deciders`, `supersedes`, `superseded-by`; index in `docs/adr/README.md`; only the owner changes a status; the number is the next free one; CI checks unique numbers and an up-to-date index |
| Requirements register | one file `docs/requirements/requirements.md` with FR and NFR tables; columns MoSCoW, Phase, acceptance criterion in EARS, Source, Status; IDs never reused, a withdrawn requirement becomes `deprecated (→ FR-NN)`; new rows appended at the end; CI checks unique IDs |
| `docs/` spine | `product.md`, `tech.md`, `structure.md`, `architecture.md` (C4 L1–L2, arc42-lite), `domain-model.md`, `GLOSSARY.md`, `roadmap.md`, `requirements/`, `adr/`, `ux/` (UI products only); the API contract in its own directory |
| Specs and docs | specs after merge are history, `docs/` is the living state (ADR-0005) |

### Consequences
- Good: a requirement change is a new row plus `deprecated`; history is kept.
- Good: `spec.md` cites IDs from the register.
- Bad: the register grows; it is read by ID ranges.

### Confirmation
A hook or extension `requirements` (as in control-plane) loads and checks the
register rows around specify and clarify; commits touching `docs/` name the IDs.
`scripts/ci/check_doc_ids.py` checks ADR numbers, the index and requirement IDs.

## Pros and Cons of the Options

### 1. control-plane + EARS + steering + architecture + glossary + roadmap
- Good: proven in practice.
- Good: covers requirement changes through `deprecated` and a new row.
- Bad: more files in `docs/`.

### 2. control-plane without additions
- Good: minimal.
- Bad: no cheap, stable product context.

### 3. PRD per feature
- Good: familiar to the business.
- Bad: duplicates `spec.md`.

## More Information
- Migrated from vault:ADR-0006 (accepted 2026-11-28, three separate decisions;
  summarised in ADR-0001).
- Related: ADR-0003 (union merge for the register and this index); vault:ADR-0020
  (product lifecycle, source of `domain-model.md`; summarised in ADR-0001).
- Requirements: NFR-02.
