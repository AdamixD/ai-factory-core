# Review record: 193-stacks-building-blocks

## Round 1 – 2026-12-06 – `e6f11f5`

Axes: spec, standards

Reviewers: subagent, claude-opus-5-5

| ID | Severity | Axis | Location | Cites | Finding | Status |
|---|---|---|---|---|---|---|
| R1-1 | P1 | spec | skills/af-factory/references/status.md:16 | FR-007, FR-012, SC-003, II | The router's state document still defines `profile.ui` (`none` \| `web`, `web` when missing) while `scripts/factory_status.py` now reports `profile.provides` (a list, or `null` when `.factory/capabilities.json` is missing); `af-factory` reads its gates from this file. | fixed in 1d85140 |
| R1-2 | P1 | spec | docs/tech.md:24 | FR-013, III | The "Stack `react` (in products)" row still cites FR-13, now `deprecated (→ FR-36)`; spec FR-013 moves the citations in `docs/`. | fixed in 1d85140 |
| R1-3 | P2 | standards | generator/factory/init.py | – | `glue_values` takes `directory` from the first package providing a capability but `dev-port` from any later one; with two packages providing the same capability a glue file can mix their values. | fixed in 1d85140 |
| R1-4 | P2 | spec | docs/tech.md:22 | FR-006, II | The "Product skills" row still says `af-prototype` and `af-ui` are for stack `react`; both are now selected by `provides:ui`. | fixed in 1d85140 |

Verdict: blocked

## Round 2 – 2026-12-06 – `1d85140`

Axes: spec, standards

Reviewers: subagent, claude-opus-5-5

No findings.

Verdict: pass

## Round 3 – 2026-12-06 – `fe74255`

Axes: spec, standards

Reviewers: subagent, claude-opus-5-5

No findings.

Verdict: pass
