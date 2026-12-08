# Review record: 360-register-merge-by-id

## Round 1 – 2026-12-08 – `12d1bd1`

Axes: spec, standards

Reviewers: subagent, claude-opus-5-5

| ID | Severity | Axis | Location | Cites | Finding | Status |
|---|---|---|---|---|---|---|
| R1-1 | P1 | spec | docs/architecture.md:70 | II, FR-009 | Product sync is described as re-applying only the `AGENTS.md` block and text outside it as never touched (also the diagram at :44); sync now also owns a `.gitattributes` block. | fixed in `a880546` |
| R1-2 | P1 | spec | docs/tech.md:419 | II, FR-009 | The sync exemption description names only `AGENTS.md` for rule 5; it now covers `.gitattributes` too. | fixed in `a880546` |
| R1-3 | P1 | spec | docs/tech.md:357 | II, FR-009 | The manifest format says only `AGENTS.md` is stored as the hash of its block; `.gitattributes` is too. | fixed in `a880546` |
| R1-4 | P1 | spec | docs/runbooks/product-sync.md:133 | II, FR-009 | The Merge section names only `AGENTS.md` changing inside its block for the exemption; `.gitattributes` must too. | fixed in `a880546` |
| R1-5 | P2 | standards | scripts/merge_registers.py:163 | – | Three conflict and fallback paths have no test: moved to different tables, a cell count change without appended columns, a merged row whose table the text merge removed. | fixed in `a880546` |
| R1-6 | P2 | standards | scripts/merge_registers.py:329 | – | A `RuntimeError` of `git_merge_file` in the fallback branch is not caught: a traceback with exit 1 instead of exit 2. | fixed in `a880546` |
| R1-7 | P3 | standards | scripts/tests/test_update_branch.sh:145 | – | Cases 5 and 6 edit live roadmap rows (T-33, T-35, T-27); `cell()` silently does nothing for a missing ID. | fixed in `a880546` |
| R1-8 | P3 | standards | scripts/tests/test_update_branch.sh:31 | – | The comment names the hand merge case 8; it is case 7. | fixed in `a880546` |
| R1-9 | P3 | standards | generator/factory/product.py:109 | – | The block file → source mapping is written twice (`render_block`, `expected`). | fixed in `a880546` |
| R1-10 | P3 | standards | generator/factory/product.py:141 | – | `overridden()` and `Report.overridden` share a name. | fixed in `a880546` |
| R1-11 | P3 | standards | docs/structure.md:87 | – | The new structure entries cite #360 but not ADR-0073. | fixed in `a880546` |
| R1-12 | P3 | spec | specs/360-register-merge-by-id/research.md:44 | FR-009 | R3 still says the product's `.gitattributes` is never synced. | fixed in `a880546` |
| R1-13 | P3 | spec | generator/factory/product.py:143 | FR-009 | `overridden()` also lists a line with the same value as the block's (`docs/sources/README.md merge=union`), which the block does not override. | fixed in `a880546` |
| R1-14 | P3 | spec | .github/workflows/ci.yml:487 | plan.md, tasks.md | The new Init smoke assertions are named in neither plan.md nor T015. | fixed in `a880546` |
| R1-15 | P3 | spec | specs/360-register-merge-by-id/spec.md:120 | – | User Story 4 precedes User Story 3 and FR-009 precedes FR-008. | fixed in `a880546` |

Verdict: blocked

## Round 2 – 2026-12-08 – `a880546`

Axes: spec, standards

Reviewers: subagent, claude-opus-5-5

| ID | Severity | Axis | Location | Cites | Finding | Status |
|---|---|---|---|---|---|---|
| R2-1 | P3 | standards | scripts/merge_registers.py:333 | – | The `except RuntimeError` around the fallback's `git_merge_file` repeats the handler above it; one outer `try` would do, and no test reaches either exit-2 path. | open |

Verdict: pass with remarks

## Round 3 – 2026-12-08 – `31edd0f`

Kind: technical – base merge: develop's #362 conflicted with this branch in the prose of docs/structure.md (the review record line and the .gitattributes line); the registers and the roadmap merged through the driver

Scope: narrow

Axes: spec, standards

Reviewers: subagent, claude-opus-5-5

No findings.

Verdict: pass
