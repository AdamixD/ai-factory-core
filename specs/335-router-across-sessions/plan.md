# Implementation Plan: Router across sessions

**Branch**: `feat/335-router-across-sessions` | **Date**: 2026-12-08 | **Spec**: [spec.md](spec.md)

## Summary

Four process fixes from #203 Part 2, decided at the feature grilling (spec Clarifications D1–D4):
the router stops looping at P0b and names the P0 step on a product's `docs/` branch (C-6); the
router reports `proposed` ADRs and requirement rows and names them beside the next work (ADR-0069);
a managed script `scripts/next_id.py` gives the next free document ID across open pull requests;
`af-grilling` writes a product's one-page `docs/product.md` (closes #321).

## Technical Context

**Language**: Python 3 standard library (router, script, tests); Markdown (skills, docs, ADR).
**Dependencies**: `git`; `gh` optional (`next_id.py` and the router run without it).
**Testing**: `python3 -m unittest discover -s scripts/tests`; `af-factory` evals (fixture states);
`generator/factory_sync.py --check`; `check_doc_ids.py`; the init smoke for the managed list.
**Constraints**: the status document stays schema 1 (additive key; the dashboard schema leaves
`status` open, `dashboard/dashboard.schema.json`); `next_id.py` is a managed file, so it reaches
products through `factory init` and product sync (ADR-0022, ADR-0064).

## Constitution Check

| Principle | Result |
|---|---|
| I. Spec-driven | Pass – this spec, plan and tasks; grilling decisions D1–D4 in the spec |
| II. `docs/` is the living state | Pass – `docs/tech.md`, `docs/structure.md`, status reference, roadmap row, `AGENTS.md` in this pull request |
| VII. Decisions are recorded | Pass – ADR-0069 `proposed`; the maintainer sets its status |
| VIII. English | Pass |

## Design decisions

1. **Status document** (`scripts/factory_status.py`, `skills/af-factory/references/status.md`):
   new top-level key `decisions` = `{"adrs": [...], "requirements": [...]}` – the IDs of ADRs
   whose frontmatter status is `proposed` (sorted) and of FR and NFR rows whose Status cell is
   `proposed` (register order). Present in core and products, `{"adrs": [], "requirements": []}`
   when none. `requirements` keeps its counts. Schema stays 1 (additive).
   The dashboard ignores `status.decisions`: its Decisions and Requirements pages already list
   every ADR and row with its status (`dashboard/src/features/registers/`), so no screen changes;
   only its fixture `dashboard/src/test/dashboard.fixture.json` gains the key.
2. **C-6 at P0b** (`start_work`): when there is no roadmap, sources are registered and no FR is
   accepted: with `decisions.requirements` non-empty → `af-requirements` "ask the maintainer to
   accept or change FR-01, FR-02, … (proposed, none accepted)"; with none → `af-grilling` +
   `af-requirements` as today (the grilling `why` now names `docs/product.md` too).
3. **C-6 on a `docs/` branch** (`compute_step`, lean): for a product with no `docs/roadmap.md`,
   `next` = the steps `start_work` gives on `develop` (read from the working tree) followed by
   `af-pr`; the step stays `lean`. Core and products with a roadmap keep `af-pr` alone.
4. **Visibility** (`beside_next`): on `develop` with a roadmap, after bugs and deferred findings,
   one entry `af-adr` / `af-requirements` naming the `proposed` IDs: "waiting for the
   maintainer's decision: ADR-…, FR-…; accept or reject (ADR-0069)"; no gate. The P0b case
   already names the rows (decision 2).
5. **Backfill of `docs/product.md`** (`beside_next`, products only): with a roadmap and no
   `docs/product.md`, an entry `af-grilling` "product level: write docs/product.md in a small
   docs/ pull request (ADR-0022, #321)".
6. **`scripts/next_id.py`** (stdlib, managed): `python3 scripts/next_id.py [--json] [--offline]
   [--kind ADR|FR|NFR|CR|E|US|T] [--root DIR]`. Sources, highest number per kind:
   - `origin/develop` (`git show origin/develop:<path>`, `git ls-tree` for `docs/adr/`), falling
     back to local `develop`;
   - the working tree (the current branch's own IDs);
   - each open pull request (`gh pr list --state open --json number,headRefOid,files`): ADR numbers
     from the paths it adds; for the registers (`docs/requirements/requirements.md`,
     `docs/requirements/changes.md`, `docs/roadmap.md`) it changes, the file at its head via
     `gh api repos/{owner}/{repo}/contents/<path>?ref=<sha>` (raw). A head that cannot be read is
     named on stderr and skipped.
   Patterns: ADR file `ADR-(\d{4})-`; register rows `| FR-NN |`, `| NFR-NN |`; changes `| CR-NNN |`;
   roadmap first cell `E<n>`, `US-<nn>`, `T-<nn>` (a letter suffix such as `US-15b` counts as 15).
   Output: one line per kind with the source of the highest ID, `ADR-0070  (highest ADR-0069 on #40)`; `--json` a map
   kind → `{next, highest, source}`; widths as the registers use (ADR 4, FR/NFR 2, CR 3, US/T 2).
   Without GitHub (`--offline`, `gh` missing or failing) it prints the local result and a line
   "open pull requests not read: <reason>". Exit 0; 2 outside a git repository.
7. **Skills**: `af-adr` step 3, `af-requirements` step 3 and `af-roadmap` (new IDs) run
   `python3 scripts/next_id.py --kind …`; IDs for branches not yet pushed come from whoever
   coordinates parallel sessions. `af-pr` step 4: the description lists the ADRs and rows the
   branch adds with status `proposed` ("Waiting for the maintainer: …"), non-blocking.
   `af-factory` step 4 names `decisions` beside the next work. `af-grilling`: new reference
   `references/product-format.md`; `product-level.md` gets "Writing the product description"
   (P0b, before `af-requirements`, from the product's sources and the owner's answers; scope check
   in change-request grilling); SKILL step 1 unchanged (it already reads it). `af-requirements`:
   a change request that changes goals, scope or users updates `docs/product.md`.
8. **Format of `docs/product.md`** (≤ one page): `# <Product>`; Problem; Users (their words);
   North Star and input metrics; Goals (G-1 …, each FR cites one); Scope; Non-goals; Constraints
   (repository visibility, data, platform); Links (register, roadmap, glossary); Sources
   (`SRC-NN@vN`). No feature list.
9. **Bootstrap runbook** (`stacks/common/template/docs/runbooks/bootstrap.md`, step 2 visibility
   sentence only): ask the maintainer; product grilling records it in `docs/product.md`
   (Constraints). The profile gets no key (spec Clarifications, D1 follow-up).
10. **`af-code-review` eval fixture**: the product.md it seeds uses Goals/Scope, not "Features";
   the seeded defect D2 (a plan task claims a `docs/product.md` update that is missing) stays,
   reworded to the scope line.
11. **ADR-0069** "Pending decisions visible and document IDs from open pull requests": context
   (ADR-0054 unseen; parallel branches), options per D2/D3, decision, confirmation
   (`test_factory_status.py`, `test_next_id.py`, the af-factory evals).
12. **Managed list**: `stacks/common/stack.yaml` gains `scripts/next_id.py`; `docs/structure.md`,
   `docs/tech.md` (router contract, the new script), `AGENTS.md` rule on IDs.
13. **Evals** (`skills/af-factory/evals/`): fixture states `p0b-open` (develop, rows proposed) and
   `p0b-open-docs` (a `docs/<n>-product-description` branch adding `docs/product.md` and the glossary, the proposed rows on `develop`); evals
   `en-p0b-accept-rows`, `pl-p0b-docs-branch`; the core eval expects the pending decisions named.

## Project Structure

```text
scripts/factory_status.py, scripts/next_id.py (new)
scripts/tests/test_factory_status.py, scripts/tests/test_next_id.py (new)
skills/af-factory/{SKILL.md, references/status.md, evals/evals.json, evals/fixture.py}
skills/af-grilling/{SKILL.md, references/product-level.md, references/product-format.md (new)}
skills/af-adr/SKILL.md, skills/af-requirements/SKILL.md, skills/af-roadmap/SKILL.md, skills/af-pr/SKILL.md
skills/af-code-review/evals/fixture.py
stacks/common/stack.yaml, stacks/common/template/docs/runbooks/bootstrap.md, stacks/common/template/AGENTS.md (if it holds the ID rule)
docs/adr/ADR-0069-*.md, docs/adr/README.md, docs/tech.md, docs/structure.md, docs/roadmap.md, AGENTS.md, CHANGELOG.md (none: release notes come from commits)
.claude/skills/af-* (generated by factory sync)
```

## Risks

- `stacks/common/stack.yaml` may get a parallel line from track A; the merge train's update
  resolves a one-line conflict.
- `gh api contents` returns at most 1 MB per file; the registers are far smaller.
