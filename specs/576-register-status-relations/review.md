# Review record: 576-register-status-relations

## Round 1 – 2026-12-11 – `14ed31c6`

Axes: spec, standards, ui

Reviewers: subagent, claude-opus-5-5

| ID | Severity | Axis | Location | Cites | Finding | Status |
|---|---|---|---|---|---|---|
| R1-1 | P1 | spec | specs/576-register-status-relations/spec.md:254 | ADR-0044, III | The spec cites roadmap item T-89 (E7, #576), but `docs/roadmap.md` has no T-89 row and no row names #576 or #574, so the `feat/` branch's issue is named by no roadmap item; the row must reach `develop` (af-roadmap) before the merge, or the citation is corrected. | fixed in `050c3a8b` |
| R1-2 | P1 | ui | dashboard/e2e/registers.spec.ts:6 | AC US3/2, AC US3/3, AC US3/4 | No end-to-end state shows a labelled relation other than "replaced by": "replaces", the "withdrawn" marker and supersedes / superseded by / refines / refined by on Decisions never reach `checkState` (screenshot and axe) in light or dark, and no rendering test covers them. | fixed in `ffa93df9` |
| R1-3 | P1 | ui | dashboard/e2e/registers.spec.ts:39 | AC US3/6 | The new test checks the open status filter's options but never calls `checkState` on that state, nor on the graph page it ends on. | fixed in `ffa93df9` |
| R1-4 | P2 | spec | specs/576-register-status-relations/tasks.md:103 | FR-24, ADR-0037 | T025–T027 are open; the register baselines under `dashboard/e2e/__screenshots__/registers.spec.ts/` are unchanged, so CI's visual comparisons fail until T027 brings the baselines from CI. | carried: R2-1 |
| R1-5 | P2 | standards | scripts/tests/test_check_doc_ids.py:428 | AGENTS.md Checks | `CellsCase`, `CellCountCase` and their mid-module import follow the `__main__` guard, so running the file directly skips the #574 tests silently. | fixed in `ffa93df9` |
| R1-6 | P2 | standards | docs/requirements/requirements.md:5 | ADR-0007 | The register's rules section does not say that a `\|` inside a code span is written `\|` or that CI fails a row with the wrong cell count. | fixed in `ffa93df9` |
| R1-7 | P3 | spec | scripts/ci/check_consistency.py:142 | FR-001, Q9 | `statuses()` still reads change request rows with `roadmap_rules.cells` (a naive split), a second way of splitting register rows. | fixed in `ffa93df9` |
| R1-8 | P3 | spec | scripts/tests/test_factory_dashboard.py:1236 | AC US1/4 | The core test checks FR-48's Source by its prefix only and not the whole Sources of FR-43 and FR-46. | fixed in `ffa93df9` |
| R1-9 | P3 | standards | scripts/factory_dashboard.py:833 | – | `ADR_KINDS` pairs always repeat the same name; a tuple of field names says the same. | fixed in `ffa93df9` |
| R1-10 | P3 | standards | dashboard/src/features/registers/RegisterPages.tsx:235 | – | The labelled kinds are listed in `LABELLED` and as the keys of `t.registers.relations`, bridged by a cast; a drift would give an undefined label unnoticed by the type checker. | fixed in `ffa93df9` |
| R1-11 | P3 | ui | dashboard/src/lib/text/pl.ts:160 | – | The Polish labels use neuter forms ("zastąpione przez", "doprecyzowane przez") that fit a requirement but not an ADR ("decyzja") on Decisions. | fixed in `ffa93df9` |

Verdict: blocked

## Round 2 – 2026-12-11 – `050c3a8b`

Axes: spec, standards, ui

Reviewers: subagent, claude-opus-5-5

| ID | Severity | Axis | Location | Cites | Finding | Status |
|---|---|---|---|---|---|---|
| R2-1 | P2 | spec | specs/576-register-status-relations/tasks.md:103 | FR-24, ADR-0037 | T025 and T027 are open: the register baselines are unchanged and the four new states (requirements status filter open, graph opened from a relation, requirements with every relation, decisions with every relation) have none, so CI's visual comparisons fail until T027 brings the baselines from CI. | carried: R3-1 |
| R2-2 | P3 | spec | docs/tech.md:1479 | II | "every reader of the register rows" overstates: `scripts/ci/check_vectors.py` reads FR rows with its own `FR_ROW` pattern (last cell only, harmless). | fixed in `5326f094` |
| R2-3 | P3 | standards | scripts/tests/test_factory_dashboard.py:1240 | – | The local `register` holds the register's lines, while the loops after it use `register` as a register key: one name, two meanings. | fixed in `5326f094` |
| R2-4 | P3 | standards | dashboard/src/features/registers/relations.ts:12 | – | `LabelledKind` is exported but used only inside `relations.ts`. | fixed in `5326f094` |

Verdict: pass with remarks

## Round 3 – 2026-12-11 – `5326f094`

Axes: spec, standards, ui

Reviewers: subagent, claude-opus-5-5

| ID | Severity | Axis | Location | Cites | Finding | Status |
|---|---|---|---|---|---|---|
| R3-1 | P2 | spec | specs/576-register-status-relations/tasks.md:103 | FR-24, ADR-0037 | T025 and T027 are open: the register baselines are unchanged and the four new states have none, so CI's visual comparisons fail until T027 brings the baselines from CI. | fixed in `11fdf335` |

Verdict: pass with remarks

## Round 4 – 2026-12-11 – `11fdf335`

Kind: technical – ci: the visual baselines of the changed register pages and the four new states were missing (CI run 48734050324)

Scope: narrow

Axes: spec, standards, ui

Reviewers: subagent, claude-opus-5-5

No findings.

Verdict: pass
