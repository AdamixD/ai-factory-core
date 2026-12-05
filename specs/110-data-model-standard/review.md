# Review record: 110-data-model-standard

## Round 1 – 2026-12-02 – `0116439`

Axes: spec, standards

Reviewers: subagent, claude-opus-5-5

| ID | Severity | Axis | Location | Cites | Finding | Status |
|---|---|---|---|---|---|---|
| R1-1 | P1 | spec | skills/af-roadmap/evals/evals.json:129 | AC US4/3 | The eval `en-gate-p4-refusal` runs on state `p3`, which has no contract, so it cannot show that the missing logical model and `Data model` block P3 → P4; it needs a state with the contract but no data model. | fixed in `7635e2b` |
| R1-2 | P1 | spec | specs/110-data-model-standard/evals-results.md | AC US1/1, AC US1/2 | User Story 1's Independent Test names the eval `pl-first-plan` of `af-roadmap` (its `p0b` domain model changed), but no result is recorded. | fixed in `6d62cc6` |
| R1-3 | P1 | standards | scripts/tests/test_data_model_ddl.py:98 | FR-003 | Many error branches of the generator have no test (range, comparison and pattern on the wrong type, empty length or range, `check:` not starting with its column, `UK(...)` without itself or with unknown columns, a missing FK target, a Relationships row naming no table, a duplicate row, a wrong cell count, an invalid On delete, names not in snake case, a missing title line or column table, a wrong header, a table defined twice, an empty Origin). | fixed in `7635e2b` |
| R1-4 | P2 | standards | scripts/data_model_ddl.py:194 | – | The Relationships table's header is never checked, so columns in another order are misread silently; `RELATIONSHIPS_HEADER` holds a count. | fixed in `7635e2b` |
| R1-5 | P2 | standards | scripts/data_model_ddl.py:143 | – | A `pattern` with a comma outside brackets is split into two constraints and the error names the fragment. | fixed in `7635e2b` |
| R1-6 | P2 | spec | skills/af-code-review/references/axis-data.md:23 | AC US4/1, AC US4/2 | No eval shows axis `data` reporting an unmarked personal column or a production type change without expand/contract. | carried: R2-1 |
| R1-7 | P3 | standards | .github/workflows/ci.yml:107 | – | The step name lists the tests it runs but not the data model's. | fixed in `7635e2b` |
| R1-8 | P3 | standards | skills/af-roadmap/evals/fixture/fixture.py:177 | – | The `variant` definition in `CR_DOMAIN` copies the `CR_GLOSSARY` string instead of reading it. | fixed in `7635e2b` |
| R1-9 | P3 | spec | stacks/common/template/AGENTS.md:71 | I | The template's `AGENTS.md` and the CI names in its `docs/tech.md` change, but plan.md and tasks.md do not name them. | fixed in `6d62cc6` |

Verdict: blocked

## Round 2 – 2026-12-02 – `6d62cc6`

Axes: spec, standards

Reviewers: subagent, claude-opus-5-5

| ID | Severity | Axis | Location | Cites | Finding | Status |
|---|---|---|---|---|---|---|
| R2-1 | P2 | spec | skills/af-code-review/references/axis-data.md:23 | AC US4/1, AC US4/2 | No eval shows axis `data` reporting an unmarked personal column or a production type change without expand/contract. | deferred: #111 |

Verdict: pass with remarks

## Round 3 – 2026-12-02 – `5a9c2e1`

Axes: spec, standards

Reviewers: subagent, claude-opus-5-5

No findings.

Verdict: pass
