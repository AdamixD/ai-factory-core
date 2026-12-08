# Review record: 336-fastapi-data-model

## Round 1 – 2026-12-08 – `c580336`

Axes: spec, standards, data, contract

Reviewers: subagent, claude-opus-5-5

| ID | Severity | Axis | Location | Cites | Finding | Status |
|---|---|---|---|---|---|---|
| R1-1 | P1 | spec | stacks/fastapi/template/scripts/schema_compare.py:68 | FR-005 | The identity comparison has no test and no golden mutation: a regression that drops identity from the column description would pass every check. | fixed in `fd40bd4` |
| R1-2 | P1 | spec | specs/336-fastapi-data-model/spec.md:178 | AC US4/2 | Nothing checks that the `unit-column` and `discount` eval fixtures' models pass `data_model_ddl.py --check` and `data_model_package.py --check`, nor keeps it true. | fixed in `fd40bd4` |
| R1-3 | P2 | data | stacks/fastapi/template/scripts/baseline_migration.py:93 | FR-004, FR-002 | The baseline seeds a user table without checking that it has `subject_id` under a unique key; the seed and the helper's `ON CONFLICT (subject_id)` then fail later with a raw database error. | fixed in `fd40bd4` |
| R1-4 | P2 | data | stacks/fastapi/managed/api/app/core/audit.py:156 | ADR-0039 | A product whose baseline ran before this release cannot regenerate it; neither the error message nor `af-fastapi` names the later migration that adds the user table and seeds the system user. | fixed in `fd40bd4` |
| R1-5 | P3 | contract | stacks/fastapi/golden/contracts/openapi.yaml:4 | – | The golden contract makes breaking changes and keeps `1.0.0`; either raise the major version or say in the spec why the baseline of gate 2 keeps it. | fixed in `fd40bd4` |
| R1-6 | P3 | spec | specs/336-fastapi-data-model/plan.md:136 | – | Plan decision 7 and research R8 describe `alias_generator`, `from_attributes` and `AliasPath`; the build uses explicit aliases, `from_row` and a `category_uid` property. | fixed in `fd40bd4` |
| R1-7 | P3 | standards | skills/af-fastapi/evals/evals.json:15 | – | Two expectations share one line. | fixed in `fd40bd4` |
| R1-8 | P3 | standards | stacks/fastapi/template/scripts/baseline_migration.py:30 | – | The subject `system` and the defaults `audit` / `app_user` are written in the template script and the managed module; a later change of one drifts silently. | fixed in `fd40bd4` |
| R1-9 | P3 | standards | stacks/fastapi/managed/api/tests/test_audit.py:281 | – | The configuration test passes without checking anything when `model.json` is missing; a skip would say so. | fixed in `fd40bd4` |
| R1-10 | P3 | standards | stacks/fastapi/managed/api/tests/test_audit.py:218 | – | The concurrency test relies on a sleep; it may pass without taking the `ON CONFLICT DO NOTHING` path. | fixed in `fd40bd4` |
| R1-11 | P3 | data | stacks/fastapi/golden/docs/domain-model.md:16 | – | The user definition says every user is created by the API on its first write; the seeded system user is not. | fixed in `fd40bd4` |

Verdict: blocked

## Round 2 – 2026-12-08 – `fd40bd4`

Axes: spec, standards, data

Reviewers: subagent, claude-opus-5-5

| ID | Severity | Axis | Location | Cites | Finding | Status |
|---|---|---|---|---|---|---|
| R2-1 | P1 | spec | stacks/fastapi/template/scripts/baseline_migration.py:62 | I, FR-004 | The new refusal of a user table without `subject_id` under a unique key is in neither FR-004 nor US3, nor in the script's docstring, `af-fastapi` or the stack's `tech.md`. | fixed in `8753a2d` |
| R2-2 | P3 | data | stacks/fastapi/golden/docs/domain-model.md:16 | ADR-0038 | The user concept's Lifecycle cell still says only "created on the first write of the subject"; the seeded system user is not (also in the discount fixture). | fixed in `8753a2d` |

Verdict: blocked

## Round 3 – 2026-12-08 – `8753a2d`

Axes: spec, standards, data

Reviewers: subagent, claude-opus-5-5

No findings.

Verdict: pass

## Round 4 – 2026-12-08 – `159a447`

Kind: technical – base merge: origin/develop `fa87857` (#353) conflicted in docs/roadmap.md; develop's rows T-35, T-36, US-29 and US-30 kept with this branch's US-32 row

Scope: narrow

Axes: spec, standards

Reviewers: subagent, claude-opus-5-5

No findings.

Verdict: pass
