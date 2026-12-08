# Review record: 337-er-diagrams

## Round 1 – 2026-12-08 – `2940330`

Axes: spec, standards

Reviewers: subagent, claude-opus-5-5

| ID | Severity | Axis | Location | Cites | Finding | Status |
|---|---|---|---|---|---|---|
| R1-1 | P1 | spec | scripts/data_model_diagram.py:941 | FR-008, FR-010, FR-011, spec Edge Cases | When a line cannot be routed at the largest gap, `draw()` skips `render()` for that view, so default mode does not write that diagram for inspection (the spec's edge case and contracts/cli.md) and an older SVG stays; no test covers the no-route error, the inspection write or `--write-layout` without `model.json` (exit 2). | fixed in `47a5968` |
| R1-2 | P1 | spec | docs/tech.md:810 | II | The list of globs the common layer declares for class `data` misses `docs/data-model-layout.json`, which `stacks/common/stack.yaml` now declares. | fixed in `47a5968` |
| R1-3 | P2 | spec | skills/af-derive-model/SKILL.md:134 | FR-014 | The visual check went into the existing Derive step 10 handoff checklist, but spec.md (FR-014, the Clarification, US4's Independent Test) still asks for a `## Handoff checklist` section; amend the spec or note the decision. | fixed in `47a5968` |
| R1-4 | P2 | spec | scripts/tests/test_data_model_diagram.py:203 | AC US2/2, SC-002 | No test checks that a geometry finding is reported as `ERROR GR-DATA-019 <diagram>: …`; the lint tests check the message body only. | fixed in `47a5968` |
| R1-5 | P2 | spec | docs/tech.md:330 | II | The product sync paragraph still says sync runs only `scripts/data_model_package.py`; it does not name the diagram script or its conflict. | fixed in `47a5968` |
| R1-6 | P2 | standards | generator/factory/data_model.py:56 | – | No test covers a failing `scripts/data_model_diagram.py` during sync (a conflict naming that script). | fixed in `47a5968` |
| R1-7 | P2 | standards | scripts/data_model_diagram.py:932 | – | `draw()` and `load_layout()` read `t["physical"]` and `t["kind"]` outside the validation of `build_view()`, so a malformed table entry ends in a traceback instead of the message of contracts/cli.md; validate the table entries once in `load_model()`. | fixed in `47a5968` |
| R1-8 | P3 | spec | specs/337-er-diagrams/contracts/layout-file.md:29 | FR-009 | The error list reads as if a technical table in `tables` were an error; the code applies it to the physical diagram only, as the format reference says. | fixed in `47a5968` |
| R1-9 | P3 | spec | skills/af-derive-model/SKILL.md:19 | II | The skill's flow diagram shows the package as 11 CSV files and `model.json`, without the two diagrams. | fixed in `47a5968` |
| R1-10 | P3 | standards | scripts/tests/test_data_model_diagram.py:260 | – | `Command` and `Placement` create temporary directories with `mkdtemp()` and never remove them; their `setUp` and `args()` are duplicated. | fixed in `47a5968` |
| R1-11 | P3 | standards | scripts/data_model_diagram.py:773 | – | The box-overlap margin of the lint is a bare `8` instead of a named constant. | fixed in `47a5968` |

Verdict: blocked

## Round 2 – 2026-12-08 – `47a5968`

Axes: spec, standards

Reviewers: subagent, claude-opus-5-5

No findings.

Verdict: pass
