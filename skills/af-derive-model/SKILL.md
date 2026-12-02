---
name: af-derive-model
description: "Derive the logical data model docs/data-model.md and the first API contract contracts/openapi.yaml (0.x) from the domain model, the accepted prototype or the source materials (stage P3). Use when the product reaches P3, or when asked for the data model, the database schema or the API contract."
metadata:
  author: ai-factory-core
  scope: "kind:product"
---

# af-derive-model

Stage P3 turns what the product owner accepted into the two artefacts the backend
builds on (core FR-16, core ADR-0025): **derive**, never invent. Every entity, column,
path and schema traces to a GLOSSARY term, an FR, a prototype schema or a source.

```text
docs/domain-model.md ─┐
web/src/domain/*.ts ──┼─> docs/data-model.md ─> contracts/openapi.yaml (0.x) ─> validator
docs/sources/ (ui: none)
```

## Steps

1. **Check the gate.** Read `.factory/factory.yaml` and `docs/roadmap.md`. The
   Stage must be P3. With `ui: web` an acceptance record
   `docs/ux/acceptance/prototype-vN.md` must exist; use the latest. Otherwise stop
   and name the missing step (`af-prototype` acceptance, then `af-roadmap`). Done
   when the inputs below are known.
2. **Read the inputs.** `docs/GLOSSARY.md`, `docs/domain-model.md` (concepts,
   relationships, lifecycles), the FR rows of the register; with `ui: web` the Zod
   schemas in `web/src/domain/` and the mock handlers at the accepted commit,
   with the record's changes requested; with `ui: none` the archived sources that
   describe the API (API collections, sample payloads, partner contracts; their
   `content.md` or originals). A gap (a concept with no attributes, a relationship
   with unknown cardinality) is a question for the maintainer, asked before
   writing. Done when every entity of the domain model has its attributes and
   every relationship its cardinality.
3. **Start the feature.** The data model and the contract land in one pull
   request on the full Spec Kit path, because it adds `contracts/`: feature
   grilling (`af-grilling`), then `/speckit-specify` with the roadmap item's issue,
   which creates the `feat/` branch. Write the files below on that branch. Done
   when you are on the feature branch.
4. **Write `docs/data-model.md`** in the format of
   [references/data-model-format.md](references/data-model-format.md): tables for
   what the product stores, computed values for what it returns without storing.
   Done when every domain-model concept the product stores has a table, every
   value it only computes has a section, and every column and field has an
   origin.
5. **Write `contracts/openapi.yaml`** by the rules of
   [references/contract-rules.md](references/contract-rules.md); a draft the
   feature's plan puts in `specs/<feature>/contracts/` changes in the same pull
   request as the canon. Done when every resource of the data model the product
   exposes has its paths and schemas.
6. **Validate**:
   ```bash
   uvx --from 'openapi-spec-validator==0.9.0' openapi-spec-validator contracts/openapi.yaml
   python3 scripts/ci/check_contract.py --base origin/develop
   ```
   Done when both pass.
7. **Compare with the prototype** (`ui: web`): for each Zod schema and its
   contract schema, compare field names, types, formats, required-ness, limits
   and enumerations. List every difference with your recommendation (usually the
   contract follows the accepted prototype, unless an FR or a source says
   otherwise) and ask the maintainer which is right. Fix the contract or record
   the prototype change as a follow-up. Done when no difference is undecided.
8. **Report**: the entities and the endpoints in a few lines, the decisions taken,
   and the next step: run `af-roadmap` to pass the P3 gate.
