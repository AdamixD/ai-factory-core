# Review record: 395-planned-invariant-vectors

## Round 1 – 2026-12-09 – `7c5deed`

Axes: spec, standards

Reviewers: subagent, claude-opus-5-5

| ID | Severity | Axis | Location | Cites | Finding | Status |
|---|---|---|---|---|---|---|
| R1-1 | P1 | spec | stacks/fastapi/golden/contracts/openapi.yaml:102 | I, FR-004 | The `patch` block went in between the `"404"` and `"422"` responses of `deleteItem`: `deleteItem` lost its `422`, and `noteItem` declares `"422"` twice, which YAML forbids and PyYAML hides. Move the block below `deleteItem`'s `"422"` and drop the duplicate. | fixed in `21f9cdb` |
| R1-2 | P1 | spec | – | Clarification "Products already made?" | The clarification says the change documents the path for existing products, but nothing in the range does: no text says how a product made before the fix gets the runner. | fixed in `21f9cdb` |
| R1-3 | P2 | spec | stacks/fastapi/template/tests/test_invariants.py:56 | AC US1/1, SC-001 | No test confirms that the skip is reported and names the file, and the skip message lists invariant names, not files. | fixed in `21f9cdb` |
| R1-4 | P2 | spec | stacks/fastapi/sections/tech.md:16 | II | The new texts say a file "whose every operation is planned" needs no entry; read literally this covers an invariant no operation reaches, which still needs one. | fixed in `21f9cdb` |
| R1-5 | P3 | spec | stacks/fastapi/template/app/invariants.py:4 | plan.md Design | The registry's docstring still says the runner fails on any file without an entry. | fixed in `21f9cdb` |

Verdict: blocked

## Round 2 – 2026-12-09 – `21f9cdb`

Axes: spec, standards

Reviewers: subagent, claude-opus-5-5

| ID | Severity | Axis | Location | Cites | Finding | Status |
|---|---|---|---|---|---|---|
| R2-1 | P1 | spec | skills/af-fastapi/SKILL.md:332 | FR-005 | The "Invariant vectors" paragraph of `af-fastapi`, which a product's agent reads when it builds the backend, does not say how a product made before v0.3.3 gets the runner. | fixed in `449e776` |
| R2-2 | P3 | spec | stacks/fastapi/sections/tech.md:16 | FR-005 | `docs/tech.md` and the stack's `tech.md` also offer "or registers the entry at P3", while `af-derive-model` offers only the template files and says to write no backend code at P3. | fixed in `449e776` |
| R2-3 | P3 | standards | stacks/fastapi/template/app/invariants.py:6 | – | The reworded docstring line is 120 characters long; rewrap the paragraph. | fixed in `449e776` |

Verdict: blocked

## Round 3 – 2026-12-09 – `449e776`

Axes: spec, standards

Reviewers: subagent, claude-opus-5-5

No findings.

Verdict: pass

## Round 4 – 2026-12-09 – `924bdfb`

Kind: technical – ci: the vitest step of `Template smoke (fastapi) (react fastapi)` found no web entry for the golden `note.json`

Scope: narrow

Axes: spec, standards

Reviewers: subagent, claude-opus-5-5

No findings.

Verdict: pass
