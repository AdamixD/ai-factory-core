# Review record: 303-oidc-resource-server

## Round 1 – 2026-12-07 – `e422196`

Axes: spec, standards

Reviewers: subagent, claude-opus-5-5

| ID | Severity | Axis | Location | Cites | Finding | Status |
|---|---|---|---|---|---|---|
| R1-1 | P0 | spec | stacks/fastapi/managed/api/app/core/oidc.py:67 | FR-003 | The `entra` profile does not mark its values unconfirmed, though no tenant confirmed them (Clarifications 2026-12-07). | fixed in `412bcab` |
| R1-2 | P1 | spec | stacks/fastapi/managed/compose.yaml:24 | FR-009 | The `idp` service has no healthcheck, which FR-009 and plan item 1 require. | fixed in `412bcab` |
| R1-3 | P1 | spec | stacks/fastapi/golden/golden.py:227 | FR-014 | No golden mutation for GR-AUTH-005, while FR-014 and US4 still ask for one per new rule. | fixed in `412bcab` |
| R1-4 | P1 | spec | stacks/fastapi/managed/api/tests/test_oidc.py | AC US1/2, FR-008 | No test shows that a refusal logs its reason without the token. | fixed in `412bcab` |
| R1-5 | P1 | spec | docs/tech.md:709 | II, ADR-0058 | The must-coverage evidence and the policies index still name only template tests, not managed test files. | fixed in `412bcab` |
| R1-6 | P1 | spec | docs/structure.md:129 | II | `stacks/fastapi/managed/` is described without the OIDC module and the `idp` issuer. | fixed in `412bcab` |
| R1-7 | P1 | standards | generator/factory/index.py:60 | II | The policies index branch for managed test files has no test. | fixed in `412bcab` |
| R1-8 | P2 | spec | stacks/common/glue/ui-api/docs/runbooks/local-development.md:40 | II | Product texts still say OIDC arrives with US-15 (runbook, glue `compose.yaml`, `upstream.py`); `sections/tech.md` starts only `db`. | fixed in `412bcab` |
| R1-9 | P2 | spec | stacks/fastapi/managed/api/tests/test_oidc.py | Spec Edge Cases | No test for a key id whose key has another type. | fixed in `412bcab` |
| R1-10 | P3 | standards | stacks/fastapi/template/app/routes.py:5 | – | A docstring line longer than 110 characters. | fixed in `412bcab` |
| R1-11 | P3 | spec | specs/303-oidc-resource-server/tasks.md | I | T006 names `tests/rules/README.md`, unchanged; plan item 4 names `stack.py` instead of `profile.py`. | fixed in `412bcab` |

Verdict: blocked

## Round 2 – 2026-12-07 – `412bcab`

Axes: spec, standards

Reviewers: subagent, claude-opus-5-5

No findings.

Verdict: pass

## Round 3 – 2026-12-07 – `e220942`

Axes: spec, standards

Reviewers: subagent, claude-opus-5-5

No findings.

Verdict: pass
