# Review record: 200-dashboard-contract

## Round 1 – 2026-12-06 – `6471529`

Axes: spec, standards

Reviewers: subagent, claude-opus-5-5

| ID | Severity | Axis | Location | Cites | Finding | Status |
|---|---|---|---|---|---|---|
| R1-1 | P1 | spec | scripts/factory_dashboard.py:67 | FR-34, AC US4/2 | Any bare `E<n>`, `US-<nn>` or `T-<nn>` in an ADR or spec becomes a `cites` edge to this repository's item of that ID, although such IDs also name design rules (ADR-0036 "E1–E10") and pilot products' items; the trace shows false links. | fixed in 4194677 |
| R1-2 | P1 | standards | scripts/tests/test_factory_dashboard.py | SC-001, spec Edge Cases | Edge cases of the spec have no test: `github.truncated` (100 open pull requests, a pull request with 100 files), the cap of 100 on `release.since`, and a spec directory whose issue no roadmap item names. | fixed in 4194677 |
| R1-3 | P2 | standards | scripts/factory_dashboard.py:343 | – | Error paths without a test: the `gh issue list` fallback without `issueType`, malformed gh output, exit 2 for a `--root` that cannot be entered. | fixed in 4194677 |
| R1-4 | P2 | standards | scripts/factory_dashboard.py:59 | FR-002 | `REVIEW_MARKER` copies `review_summary.MARKER` and the verdict, gate and round regexes re-parse its format; a change of the comment format drifts silently. | fixed in 4194677 |
| R1-5 | P2 | spec | docs/tech.md:642 | II | Docs and plan say every schema object is closed, but `status` is open (`additionalProperties: true`) and only its top-level keys are checked. | fixed in 4194677 |
| R1-6 | P3 | standards | specs/200-dashboard-contract/plan.md:26 | – | The Constitution Check cites "IV. Tests first for behaviour"; principle IV is "No Fork of Spec Kit", and II (docs in the same pull request) is missing. | fixed in 4194677 |
| R1-7 | P3 | standards | scripts/factory_dashboard.py:425 | – | `except (KeyError, AttributeError, TypeError)` around all of `shape_github` reports the script's own bugs as "unexpected gh output". | fixed in 4194677 |
| R1-8 | P3 | spec | specs/200-dashboard-contract/spec.md:161 | FR-003 | FR-003 says merged pull requests come from the history of HEAD; the plan and the code use `develop`. | fixed in 4194677 |
| R1-9 | P3 | spec | specs/200-dashboard-contract/plan.md:65 | – | Plan decision 7 omits the `cites` edges from merged commit subjects and open pull request titles. | fixed in 4194677 |
| R1-10 | P3 | spec | scripts/tests/test_factory_dashboard.py:295 | AC US5/1 | The US5 fixture's branch adds only `spec.md`, not spec, plan and tasks as the scenario says. | fixed in 4194677 |
| R1-11 | P3 | spec | dashboard/dashboard.schema.json | FR-34 | FR-34's product node types (data-model entities, the contract) are neither in the schema nor named as later work. | fixed in 4194677 |

Verdict: blocked

## Round 2 – 2026-12-06 – `c609698`

Axes: spec, standards

Reviewers: subagent, claude-opus-5-5

| ID | Severity | Axis | Location | Cites | Finding | Status |
|---|---|---|---|---|---|---|
| R2-1 | P3 | standards | scripts/factory_dashboard.py:598 | – | `stage.stages` comes from `roadmap_rules.stage_list`, which reads the kind again, while `factory_status` checked `stage.current` with `stages_for(profile["kind"], profile["provides"])`; the profile in hand would use exactly the router's input. | open |
| R2-2 | P3 | standards | scripts/tests/test_factory_dashboard.py:249 | – | The helper `patched` re-implements `unittest.mock.patch.multiple`. | open |
| R2-3 | P3 | standards | scripts/tests/test_factory_dashboard.py:491 | – | Two blank lines before a method of class `Graph` (PEP 8: one). | open |

Verdict: pass with remarks
