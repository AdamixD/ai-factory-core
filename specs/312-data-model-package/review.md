# Review record: 312-data-model-package

## Round 1 – 2026-12-08 – `a63f4ec`

Axes: spec, standards

Reviewers: subagent, claude-opus-5-5

| ID | Severity | Axis | Location | Cites | Finding | Status |
|---|---|---|---|---|---|---|
| R1-1 | P1 | standards | scripts/tests/test_data_model.py:166 | VI | Several MUST branches have no negative test: GR-DATA-001 not snake case and reserved word, GR-DATA-003 duplicate constraint name and `set null` on a required or identifying key, GR-DATA-002 identifying and subtype key shapes. | fixed in `ad3ab99` |
| R1-2 | P1 | spec | docs/tech.md:389 | II, FR-014 | The "Product sync" section neither lists `docs/generated/data-model/**` as an exempt path nor says that sync regenerates the package and reports a rejected model as a conflict. | fixed in `ad3ab99` |
| R1-3 | P1 | spec | docs/runbooks/product-sync.md:56 | II, FR-014, ADR-0068 | The runbook's conflicts do not cover a model the package script rejects; the fixes are to repair the model or add the legacy marker in a documentation-only pull request before the sync. | fixed in `897d5a8` |
| R1-4 | P1 | spec | specs/312-data-model-package/tasks.md:26 | I, FR-007 | T008 promises that `to_json()` is checked against the schema, but no test validates `model.json` (generated or golden) against `data-model.schema.json`. | fixed in `ad3ab99` |
| R1-5 | P2 | spec | docs/roadmap.md:21 | III | The split item is US-32 on the roadmap but US-29b in the spec, plan, tasks and the US-29 row; the spec says US-29 is done when both merge, the roadmap makes US-32 its own item. | fixed in `ad3ab99` |
| R1-6 | P2 | spec | docs/structure.md:127 | II | The managed schema list of `stacks/common/` lacks `managed/data-model.schema.json` and its product path. | fixed in `ad3ab99` |
| R1-7 | P2 | spec | skills/af-roadmap/evals/fixture/fixture.py | I | No task covers the rewrite of the af-roadmap and af-code-review eval fixtures and expectations into the convention. | fixed in `ad3ab99` |
| R1-8 | P2 | standards | generator/factory/product.py:458 | – | No test covers the call of `data_model.regenerate` from `ProductSync`. | fixed in `ad3ab99` |
| R1-9 | P3 | standards | scripts/data_model_ddl.py:45 | – | Dead code: `check_sql`'s `table`, `legacy()`'s `out`, `tables = None`. | fixed in `ad3ab99` |
| R1-10 | P3 | standards | scripts/tests/test_data_model.py:3 | – | The docstring says each test breaks only its rule; `assertRule` does not check that. | fixed in `ad3ab99` |
| R1-11 | P3 | standards | scripts/ci/check_contract.py:230 | – | `camel()` is a copy of `scripts/data_model.py`'s; GR-DATA-013 and GR-DATA-010 depend on the same conversion. | fixed in `ad3ab99` |
| R1-12 | P3 | spec | specs/312-data-model-package/tasks.md:44 | – | T016 and the plan name `test_data_model_ddl.py`; the file became `test_data_model_legacy.py` and the new cases are in `test_data_model_package.py`. | carried: R2-3 |
| R1-13 | P3 | spec | docs/roadmap.md:27 | – | T-29's note still says "after US-29" while its After column is US-32. | fixed in `ad3ab99` |
| R1-14 | P3 | spec | scripts/tests/test_data_model.py:231 | AC US3/1, AC US2/4 | No test of an exposed table with two `_uid` columns, nor of curly quotes in a definition. | fixed in `ad3ab99` |

Verdict: blocked

## Round 2 – 2026-12-08 – `897d5a8`

Axes: spec, standards

Reviewers: subagent, claude-opus-5-5

| ID | Severity | Axis | Location | Cites | Finding | Status |
|---|---|---|---|---|---|---|
| R2-1 | P2 | spec | docs/roadmap.md:51 | I | The maintainer's decisions D1 (one `POLICY.md` for 18 GR-DATA rules, the ten-rule split of `policies/README.md` deferred to T-34) and D2 (the eval fixtures rewritten in this pull request) are cited by the roadmap and T032 but missing from the spec's Clarifications. | fixed in `1db0699` |
| R2-2 | P2 | standards | scripts/tests/test_data_model_package.py:176 | – | The schema test requires the managed schema to be byte-equal to the spec's contract copy, which turns a feature record into a maintained copy; validate against the managed schema only. | fixed in `1db0699` |
| R2-3 | P3 | spec | specs/312-data-model-package/tasks.md:44 | – | T001 and T016 still name `scripts/tests/test_data_model_ddl.py`; the files are `test_data_model_legacy.py` and `test_data_model_package.py`. | fixed in `1db0699` |

Verdict: pass with remarks

## Round 3 – 2026-12-08 – `1db0699`

Axes: spec, standards

Reviewers: subagent, claude-opus-5-5

No findings.

Verdict: pass
