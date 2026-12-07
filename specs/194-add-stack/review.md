# Review record: 194-add-stack

## Round 1 – 2026-12-07 – `0b87c4f`

Axes: spec, standards

Reviewers: subagent, claude-opus-5-5

| ID | Severity | Axis | Location | Cites | Finding | Status |
|---|---|---|---|---|---|---|
| R1-1 | P1 | standards | generator/factory/stack.py:163 | axis-standards 3, FR-005 | No test covers the `report is None` branch (product sync finds invalid sources after the one-time files are written; the command exits 1, as `docs/tech.md` documents). Fix: a test that patches `ProductSync.apply` to return `None` and asserts exit 1 and the message. | fixed in `9846247` |
| R1-2 | P2 | spec | docs/structure.md:146 | II | The `generator/` entry lists `factory sync`, `factory init` and `stack_smoke.py` but not `generator/factory_stack.py` or `factory/stack.py`; the overview row "Product creation" of `docs/tech.md:24` names only `factory init`. | fixed in `ee831f1` |
| R1-3 | P3 | standards | generator/factory/stack.py:122 | – | `ready(self, sync)` has no return annotation (it returns `Source`). | fixed in `9846247` |
| R1-4 | P3 | standards | generator/tests/test_add_stack.py:249 | – | `RealCore.test_equivalence_both_ways` repeats the snapshot comparison of `AddCase.assertEquivalent` inline. | fixed in `9846247` |
| R1-5 | P3 | standards | generator/factory_stack.py:19 | – | The docstring lists exit 2 only as "refused"; `docs/tech.md` and `stack.py` also use 2 for a failure after the first write. | fixed in `9846247` |
| R1-6 | P3 | spec | stacks/README.md:16 | II | `AGENTS.md:39-41` and the stacks/README table say `template/` and `sections/` reach products through init only; `factory_stack.py add` also writes them. | fixed in `ee831f1` |
| R1-7 | P3 | spec | docs/roadmap.md:18 | II | The US-03 row cites FR-41, but the requirements list of epic E3 (#183) still ends at FR-40. | fixed in `ee831f1` |

Verdict: blocked

## Round 2 – 2026-12-07 – `ee831f1`

Axes: spec, standards

Reviewers: subagent, claude-opus-5-5

No findings.

Verdict: pass
