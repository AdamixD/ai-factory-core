# Review record: 184-core-roadmap

## Round 1 – 2026-12-05 – `dc81dcb`

Axes: spec, standards

Reviewers: subagent, claude-opus-5-5

| ID | Severity | Axis | Location | Cites | Finding | Status |
|---|---|---|---|---|---|---|
| R1-1 | P1 | spec | scripts/factory_status.py:492 | FR-003, SC-001 | No core test covers a `needs-clarification` item whose `decide-at:` core stage is at or before Current: `roadmap.due`, the `clarification-due` gate and the core-only "epic level" `af-grilling` step are untested; `CORE_ROADMAP` has no such row. | fixed in `59493f5` |
| R1-2 | P1 | spec | skills/af-roadmap/evals/evals.json:170 | AC US3/2 | The parent of a proposed item issue in a core refresh is never exercised: `en-core-refresh` checks it only "if it proposes an issue", and its fixture cannot trigger a proposal (T-02 has #190, T-01 stays planned). | fixed in `59493f5` |
| R1-3 | P2 | standards | scripts/factory_status.py:124 | – | `read_roadmap` takes the stages from `roadmap_rules.stage_list(Path("."))`, which parses the profile again with other defaults (`profile_ui` defaults to `web`, `read_profile` to `none`), so `profile.ui` and the stage list can disagree; `is_core` duplicates the `kind` parsing. | fixed in `59493f5` |
| R1-4 | P2 | spec | skills/af-factory/references/status.md:57 | FR-005 | The core paragraph says core works "as a product" from roadmap errors on, but for due items the router names `af-grilling` at epic level in core, not product level. | fixed in `59493f5` |
| R1-5 | P2 | spec | specs/184-core-roadmap/tasks.md:45 | SC-003 | T015 is checked, but the range holds no record of the comparison of open issues with the roadmap or its result. | fixed in `d87459d` |
| R1-6 | P3 | standards | scripts/factory_status.py:109 | – | `read_roadmap(profile)` no longer uses its `profile` parameter. | fixed in `59493f5` |
| R1-7 | P3 | spec | docs/structure.md:23 | II | The list of core CI jobs does not include the new `Roadmap` job (nor `Secrets` and `Data model`). | fixed in `59493f5` |

Verdict: blocked

## Round 2 – 2026-12-05 – `d87459d`

Axes: spec, standards

Reviewers: subagent, claude-opus-5-5

| ID | Severity | Axis | Location | Cites | Finding | Status |
|---|---|---|---|---|---|---|
| R2-1 | P1 | standards | scripts/factory_status.py:105 | axis-standards 3 | `read_profile` now reads `ui` through `profile_ui`, so a profile without `ui:` reports `web` instead of `none`, and `profile_ui` now accepts only `web` and `none`; no test covers a missing or unknown `ui` (its value and the stage list). | fixed in `1145622` |

Verdict: blocked

## Round 3 – 2026-12-05 – `1145622`

Axes: spec, standards

Reviewers: subagent, claude-opus-5-5

No findings.

Verdict: pass
