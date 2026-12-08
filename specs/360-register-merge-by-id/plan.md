# Implementation Plan: Merge the shared registers by ID

**Branch**: `feat/360-register-merge-by-id` | **Spec**: [spec.md](spec.md) | **Research**: [research.md](research.md)

## Summary

A git merge driver, `scripts/merge_registers.py`, merges the four shared files by table row ID
(ADR-0073, refining ADR-0003). `.gitattributes` names it for the four files; the merge train
passes it by `git -c`; a clone enables it with one setup line; CI `Review record` re-merges merge
commits with it; the dashboard counts its files as union files for collisions.

## Technical Context

- Python 3 standard library and `git merge-file` / `git merge-tree` (git 2.38 or later, as CI).
- Bash for `scripts/update-pr-branch.sh` (`set -u` safe with an empty driver array).
- Tests: `unittest` (`scripts/tests/test_merge_registers.py`, `test_check_review_record.py`,
  `test_factory_dashboard.py`) and `scripts/tests/test_update_branch.sh`.

## Constitution Check

- Spec-driven: issue #360, roadmap T-39, full path (a script's behaviour changes).
- Decisions recorded: ADR-0073 `proposed`; the maintainer's answers in the spec.
- English only; no secrets; no push to `develop` (the train still pushes a fast-forward of the
  head only).

## Design decisions

1. **Parsing.** A table is a line starting with `|` followed by a separator line; its rows are
   the following `|` lines. It is keyed when every row's first cell (a link's text) matches an ID
   pattern and no ID repeats in it; an empty table is keyed. The table's identity is the nearest
   heading above it plus its index under that heading.
2. **Skeleton merge.** Keyed rows are replaced by one placeholder line per table; the skeletons
   (prose, headers, separators, unkeyed tables) merge with `git merge-file`. A conflict there
   keeps git's markers and makes the file conflicted; the tables are still filled.
3. **Row merge.** All IDs of the three versions merge three-way on (table, line); both changed:
   the table three-way, then the cells three-way; when one side appended columns (its header
   extends the base's), the old cells merge and the new ones come from that side. Same cell
   changed differently, change against delete, moved to different tables → conflict markers
   around the row (`<<<<<<< ours (<ID>)`) and a message `<file>: conflict on <ID> in table
   '<heading>': <why>`.
4. **Order.** Each table takes the current side's order; rows only on the other side go after
   their preceding row on that side and after the current side's new rows that follow it (merge
   order); with no preceding row, first.
5. **Layout check.** Only when the merged header's column count differs from the base's: a new
   or changed row with another cell count is a conflict (#359). Rows with odd counts in an
   unchanged layout are left alone (research R1, FR-46).
6. **Collision.** A new ID with different rows on both sides keeps both rows and warns; CI
   `Document IDs` fails as with union (NFR-05).
7. **Fallback.** An ID in two tables of one version, or a placeholder the skeleton merge lost or
   doubled, merges the whole file with `git merge-file`.
8. **Callers.** `update-pr-branch.sh` adds `-c merge.register.name=… -c
   merge.register.driver=python3 '<its dir>/merge_registers.py' %O %A %B %P` when the file is
   next to it; `check_review_record.py` adds the same `-c` to `git merge-tree` when
   `scripts/merge_registers.py` exists; `factory_dashboard.py` treats `merge=register` like
   `merge=union`.
9. **Products.** `scripts/merge_registers.py` in the common layer's `managed:` list. A second
   block file next to `AGENTS.md` in `generator/factory/product.py` (`BLOCKS`: path → markers;
   source `stacks/common/gitattributes-block`, optional so older core fixtures need none):
   `expected()` renders it, `record()` (init) and `apply()` (sync) write it with `with_block()`
   – appended last, replaced in place later – and the manifest keeps the hash of the block.
   `overridden()` lists product lines outside the block that set an attribute the block sets
   for the same pattern; the report and the pull request body show them. The template
   `.gitattributes` loses its register section (init appends the block). `sync_exemption.py`
   rule 5 runs for every block file; a test ties its markers to `product.py`'s. The generated
   `AGENTS.md` block names the setup line. CI `Init smoke` checks that a new product's
   `.gitattributes` has the block lines and that `scripts/merge_registers.py` is there.

## Project Structure

```text
.gitattributes                         merge=register for the four files
scripts/merge_registers.py             the driver (new)
scripts/update-pr-branch.sh            passes the driver
scripts/ci/check_review_record.py      re-merges with the driver
scripts/factory_dashboard.py           merge=register files count as union files
scripts/tests/test_merge_registers.py  unit tests (new)
scripts/tests/test_update_branch.sh    train and hand-merge cases
scripts/tests/test_check_review_record.py, test_factory_dashboard.py
docs/adr/ADR-0073-….md, docs/adr/README.md, docs/tech.md, docs/structure.md, docs/GLOSSARY.md,
AGENTS.md, docs/roadmap.md
```

## Sequencing

Driver and its tests → train integration and its tests → CI re-merge and dashboard → docs and
ADR → products (per D2) → all suites.
