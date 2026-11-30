---
status: accepted
date: 2026-11-30
decision-date: 2026-11-30
deciders: Adam Dąbkowski
supersedes:
superseded-by:
---
# ADR-0022 Product file kinds – template, managed, authored – and `docs/` formats owned by the writing skill

## Context and Problem Statement
`factory init` (FR-11, roadmap F1.6) creates product repositories from core. The
files it creates have different life cycles. ADR-0013 split a product into a
managed layer (core-owned, tracked by hashes) and a local layer, and ADR-0021 made
product sync a pull request from a core tag. Neither says which files are copied
once and then belong to the product, nor where the format of product documents
such as `docs/product.md` or `docs/GLOSSARY.md` is defined.

An early design put all of it into a "base" template: CI scripts, registers and
empty skeletons of every `docs/` file. That has two flaws:
- fixes to the process in core would never reach products, because the scripts
  were copied once;
- every document format would live twice, in its skeleton and in the skill that
  writes it, and the two would drift.

Which kinds of files does a product have, who writes each, and where is a
document's format defined?

## Decision Drivers
- Process fixes in core must reach products (ADR-0021).
- One source of truth per document format.
- Products own their code and content from day one.
- Registers parsed by CI must exist before their first row (`merge=union` needs
  the file).

## Considered Options
1. Three kinds of files (template, managed, authored); a common layer applied to
   every product; the skill that writes a `docs/` file owns its format
2. One base template with all product files, including CI scripts and `docs/`
   skeletons
3. Everything managed by core, products edit only `.factory/local/`

## Decision Outcome
Chosen option: "1", because it gives each file one owner and one life cycle.

| Kind | Written by | When | Updates from core |
|---|---|---|---|
| **template** | `factory init` copies once; then the product owns it | init | none; drift is accepted |
| **managed** | `factory sync` (until F2.3 also init, from the `managed:` list) | init and every sync | yes; a hand edit is overwritten and caught by `factory sync --check` in products (F2.3) |
| **authored** | a skill at a process step, in the format from its `references/` | when the step needs it | the format comes with core, the content is the product's |

- **Layers.** `stacks/<name>/template/` holds template files; `stacks/<name>/stack.yaml`
  holds metadata that never reaches the product (`file-classes`, for stacks
  `directory`; for the common layer `managed`). The common layer
  `stacks/common/` is applied to every `kind: product` profile, never listed in
  `stacks:`, and copied to the root; each stack is copied to its `directory`.
  Two layers producing one path is an error.
- **Common layer contents**: header-only registers (`docs/sources/README.md`,
  `docs/requirements/requirements.md`, `docs/adr/README.md`),
  `.factory/factory.yaml`, the hand-written part of `AGENTS.md`, `.gitignore`,
  `.gitattributes`, the pull request template.
- **Managed files outside skills and rules** (CI workflow and check scripts, the
  merge train, the pre-push hook, `.claude/settings.json`) are listed in
  `stacks/common/stack.yaml` `managed:`; init copies them until product sync owns
  them (F2.3).
- **`docs/` formats.** A `docs/` file gets a template only when it must exist before
  its skill first runs (the registers) or when it depends on the stack (`tech.md`,
  `structure.md`, F1.6 PR 2). Every other document (`product.md`, `GLOSSARY.md`,
  `domain-model.md`, `roadmap.md`, `ux/`, `architecture.md`) is created by its
  skill when first needed, from the format in that skill's `references/`.

### Consequences
- Good: a fix to a check script or the merge train reaches every product through
  sync.
- Good: a document format changes in one place, the skill.
- Good: init is a copy plus a list; no product file is generated from code.
- Bad: until F2.3, managed files copied by init are not tracked; a product could
  edit them unnoticed.
- Bad: a product starts without `product.md` or `GLOSSARY.md`; the router
  (`af-factory`, F1.4) must name the step that creates them.

### Confirmation
- `generator/tests/test_init.py`: common layer at the root, stacks in their
  directories, collisions refused, managed files copied.
- CI `Init smoke`: a fresh product passes its own checks.
- Review: a new skill that writes a `docs/` file ships its format in
  `references/` and adds no template.

## Pros and Cons of the Options

### 1. Three kinds, common layer, formats in skills
- Good: one owner and one life cycle per file; matches ADR-0013 and ADR-0021.
- Bad: three kinds to explain; until F2.3 managed files are only copied.

### 2. One base template
- Good: simplest init; every file visible on day one.
- Bad: process fixes never reach products; formats duplicated in skeletons and
  skills; the name `base` collides with the Spec Kit preset `ai-factory-base`.

### 3. Everything managed
- Good: no drift at all.
- Bad: products cannot own their code or documents; contradicts ADR-0013's local
  layer.

## More Information
- Related: FR-11, FR-12, FR-03; ADR-0013, ADR-0016, ADR-0020, ADR-0021, ADR-0023;
  roadmap F1.6 (PR 1 of 5), F2.3.
- Design review: vault "Scenariusz od pomysłu do prototypu i modelu danych
  2026-11-30" (decisions 1–4).
