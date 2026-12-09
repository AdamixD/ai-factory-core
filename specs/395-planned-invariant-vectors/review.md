# Review record: 395-planned-invariant-vectors

## Round 1 – 2026-12-09 – `7c5deed`

Axes: spec, standards

Reviewers: subagent, claude-opus-5-5

| ID | Severity | Axis | Location | Cites | Finding | Status |
|---|---|---|---|---|---|---|
| R1-1 | P1 | spec | stacks/fastapi/golden/contracts/openapi.yaml:102 | I, FR-004 | The `patch` block went in between the `"404"` and `"422"` responses of `deleteItem`: `deleteItem` lost its `422`, and `noteItem` declares `"422"` twice, which YAML forbids and PyYAML hides. Move the block below `deleteItem`'s `"422"` and drop the duplicate. | open |
| R1-2 | P1 | spec | – | Clarification "Products already made?" | The clarification says the change documents the path for existing products, but nothing in the range does: no text says how a product made before the fix gets the runner. | open |
| R1-3 | P2 | spec | stacks/fastapi/template/tests/test_invariants.py:56 | AC US1/1, SC-001 | No test confirms that the skip is reported and names the file, and the skip message lists invariant names, not files. | open |
| R1-4 | P2 | spec | stacks/fastapi/sections/tech.md:16 | II | The new texts say a file "whose every operation is planned" needs no entry; read literally this covers an invariant no operation reaches, which still needs one. | open |
| R1-5 | P3 | spec | stacks/fastapi/template/app/invariants.py:4 | plan.md Design | The registry's docstring still says the runner fails on any file without an entry. | open |

Verdict: blocked
