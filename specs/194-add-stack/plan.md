# Implementation Plan: Add a stack to an existing product

**Branch**: `feat/194-add-stack` | **Date**: 2026-12-07 | **Spec**: [spec.md](spec.md)

## Summary

A new generator command `generator/factory_stack.py add <stack>` grows a product made by init
by one stack package. It validates everything first (the stack, init's layer validation for
the new list, collisions, the Release guard, the lock's tag, product sync's comparison), then
writes the one-time files init would have written for that stack (template, sections, newly
enabled glue), appends the stack to `stacks:` and runs product sync's `apply` in-process, which
brings the managed files, catalogue, Spec Kit layers, generated files, `AGENTS.md` block,
manifest and lock. Product sync itself is not changed. Nothing is committed.

## Technical Context

Python 3.11+, PyYAML 6.0.4 and skills-ref 0.1.1 through `uv run` (ADR-0020), like
`factory_sync.py`. Tests: `unittest` in `generator/tests/test_add_stack.py`, reusing the
fixture helpers of `test_product_sync.py` (throwaway core, products made by init
`--skip-speckit`, fake `gh`, fake Spec Kit runner); no network.

## Constitution Check

| Principle | Result |
|---|---|
| I. Spec Kit path | Pass – full path, this spec |
| II. `docs/` living state | Pass – `docs/tech.md`, `stacks/README.md`, the product-sync runbook and the roadmap in this pull request |
| III. Stable IDs | Pass – FR-41 appended (`proposed`); no ID reused |
| IV. No fork of Spec Kit | Pass – Spec Kit layers come from product sync's reinstall at the pin |
| V. One source, two agents | Pass – generated files come from `factory.build()` through sync |
| VI. Guardrails are checks | Pass – every refusal is enforced by the command and tested |
| VII. Decisions recorded | Pass – feature-scoped decisions in the spec's Clarifications; no new ADR (ADR-0047 rule 7 is implemented, not changed) |
| VIII. English, attributed | Pass |

## Project Structure

| File | Change |
|---|---|
| `generator/factory_stack.py` | new CLI (`add`; uv script header as `factory_sync.py`) |
| `generator/factory/stack.py` | new: the add operation |
| `generator/factory/init.py` | extract `section_text()` from `add_sections()` (one format for init and add) |
| `generator/tests/test_add_stack.py` | new tests |
| `docs/tech.md`, `stacks/README.md`, `docs/runbooks/product-sync.md`, `docs/roadmap.md` | documents |
| `docs/requirements/requirements.md` | FR-41 (done with the spec) |

Not touched: `generator/factory_sync.py`, `generator/factory/product.py` behaviour (only
imported), `.github/workflows/**` (US-25 owns the sync workflow), catalogue files (T-06).

## Interface

```text
uv run generator/factory_stack.py add <stack> --root <core> --product <dir> [--unreleased] [--skip-speckit]
```

Exit codes: 0 added; 1 invalid sources or conflicts reported by the sync step; 2 refused
(nothing written); 64 usage. Output: `  added <path>` per one-time file, `  changed
.factory/factory.yaml`, docs appends as `  appended docs/tech.md`, then product sync's report,
then `[ok] stack <name> added from ai-factory-core <version>` or `[FAIL] …`.

## Design (`generator/factory/stack.py`)

1. **Profile**: `read_yaml(product, PROFILE)`; `kind` must be `product`; `old = stacks`
   (strings). Refuse `common`, a stack already listed, and an unknown stack (no
   `stacks/<name>/stack.yaml` in core).
2. **Layers**: `before = layers(core, Request(name, old, product, skip_speckit=True))`,
   `after = layers(core, Request(name, old + [stack], …))`; `after.errors` → refusal with
   them (second `api`, directory clash, unknown capability).
3. **One-time files**: from `after.files`, layer `stack <stack>` (the template) and every
   `glue …` path not in `before.files` (newly enabled glue). Sections: `section_text(core,
   stack, directory, doc)` for `tech.md` and `structure.md`, appended to the product's file
   (`rstrip("\n") + "\n"` + text, exactly as `add_sections` builds it, so FR-006 holds).
4. **Collisions**: the stack's directory exists (file, directory or symlink) or any
   one-time path exists or is a symlink → refusal naming the paths; `docs/tech.md` or
   `docs/structure.md` missing → refusal.
5. **Source and lock**: `sync = ProductSync(...)`; `source = sync.source()` (guard, or
   `unreleased`); unless `--unreleased`, `sync.load(CORE_LOCK)` must name `source.tag`, else
   refuse: "the product is at <tag or no tag>; sync it to <source.tag> first
   (docs/runbooks/product-sync.md)".
6. **Clean product**: run `sync.check()` with its output captured; non-zero → refusal that
   includes the captured lines.
7. **Profile line**: rewrite `stacks: [..]` (one-line flow list, trailing comment kept) to the
   new list with a regex; anything else → refusal (checked before writing, step 4's phase).
8. **Write**: one-time files with their modes, the sections, the profile; then
   `report = sync.apply(source)`; `sync.print_report(report)`. `None` or conflicts → exit 1.
   An `OSError` or `Refused` after the first write prints the written paths and "restore the
   working tree with git" and exits 2.

Equivalence (FR-006): with the same core and `--skip-speckit`, init `[react]` + add `fastapi`
and init `[react, fastapi]` have the same files byte for byte (the profile's `core-commit`
is the same core commit; no constitution without Spec Kit); `[fastapi]` + `react` equals init
`[fastapi, react]`.

## Tests (`generator/tests/test_add_stack.py`)

- equivalence both ways, `--check` exit 0 after the add, lock tag and commit (US1, FR-006);
- the release path: tagged throwaway core with a published Release (fake `gh`), lock naming
  the tag → added; lock naming another tag → refused (US2.5); guard failure → refused (US2.6);
- refusals with a byte-identical product: listed stack, `common`, unknown stack, second
  `api` (a throwaway core stack providing `api`), existing `api/` and existing
  `compose.yaml`, missing `docs/tech.md`, a hand-edited managed file, a block-style
  `stacks:` profile (US2);
- `--unreleased` records `tag: null` (US3); nothing committed (US1.3);
- CLI usage errors (no subcommand, unknown flag) → 64.

## Open questions

None – the grilling of 2026-12-07 settled them (spec Clarifications).
