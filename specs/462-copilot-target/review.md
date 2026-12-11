# Review record: 462-copilot-target

## Round 1 – 2026-12-10 – `1ba09b4d`

Axes: spec, standards

Reviewers: subagent, claude-opus-5-5

| ID | Severity | Axis | Location | Cites | Finding | Status |
|---|---|---|---|---|---|---|
| R1-1 | P1 | spec | docs/tech.md:7 | II, FR-010 | The `Agents` row of the stack table still says `factory sync` generates the Claude files and that the `copilot` target is planned in E6 (US-42); this change ships it. | fixed in `2f872db2` |
| R1-2 | P1 | spec | docs/tech.md:292 | II, FR-010 | The generator section still lists the Copilot target under "Not in v0", contradicting the Copilot output described in the same section. | fixed in `2f872db2` |
| R1-3 | P1 | spec | docs/structure.md:56 | II, FR-010 | The repository tree still shows `.github/skills/` as "Copilot skills (planned F2.5)" and does not list the generated `.github/skills/af-*`, `.github/instructions/af-*` and `.github/agents/af-*`. | fixed in `2f872db2` |
| R1-4 | P2 | spec | generator/tests/test_product_sync.py:980 | AC US2/3 | No test shows that a Copilot file is recorded in `.factory/manifest.json`, or that product-mode `--check` reports a hand-edited Copilot file. | fixed in `2f872db2` |
| R1-5 | P2 | spec | docs/roadmap.md:54 | – | US-42 is `done` while its `After` still names T-64, which is `ready`; the note explains it, but the row breaks the meaning of `After`. | fixed in `482c5f12` |
| R1-6 | P3 | spec | docs/tech.md:305 | FR-007 | Init step 2 names `claude` as the first integration and then `copilot`; with `--agents copilot` the first is `copilot` and nothing more is installed. | fixed in `2f872db2` |
| R1-7 | P3 | standards | generator/factory/init.py:393 | – | The `install_speckit` docstring opens with "every integration of the lock" and ends saying only the profile's `agents` are installed. | fixed in `2f872db2` |
| R1-8 | P3 | standards | generator/factory/targets/copilot.py:26 | – | The Copilot target imports `rules_body` from the Claude target; shared code fits a neutral module. | fixed in `2f872db2` |
| R1-9 | P3 | standards | generator/factory/profile.py:484 | – | A repeated unknown value gives two "unknown" errors and no "listed twice"; `factory_init.py` prints only the first error. | fixed in `2f872db2` |

Verdict: blocked

## Round 2 – 2026-12-10 – `482c5f12`

Axes: spec, standards

Reviewers: subagent, claude-opus-5-5

| ID | Severity | Axis | Location | Cites | Finding | Status |
|---|---|---|---|---|---|---|
| R2-1 | P3 | standards | generator/tests/test_copilot.py:57 | – | The table-driven test special-cases the repeated unknown value (`2 if value == ["cursor", "cursor"] else 1` and a second assertion after the loop); the expected count would read better as a table column or its own test. | deferred: #503 |

Verdict: pass with remarks
