# Review record: 304-service-to-service-auth

## Round 1 – 2026-12-08 – `cb82ac0`

Axes: spec, standards

Reviewers: subagent, claude-opus-5-5

| ID | Severity | Axis | Location | Cites | Finding | Status |
|---|---|---|---|---|---|---|
| R1-1 | P0 | spec | scripts/ci/check_upstreams.py:51 | AC US5/2 | An OIDC upstream entry with a client secret fails the list check, but the output never names GR-AUTH-008: check-jsonschema prints no `$comment`, and the script's hint names only GR-AUTH-002; its docstring omits the new OIDC refusals, and the golden mutation expects only `contracts/upstreams.yaml`. | fixed in `1efb211` |
| R1-2 | P1 | standards | stacks/fastapi/managed/api/app/core/oidc_client.py:216 | Spec Edge Cases | No test covers an unreachable or failing token endpoint (`httpx2.HTTPError`, `ValueError` → `TokenError`, nothing cached, nothing secret logged) or an answer without `access_token`. | carried: R2-1 |
| R1-3 | P1 | spec | docs/tech.md:71 | II, FR-010 | docs/tech.md still says the template smoke uses the local issuer for one authorised call; the smoke now also makes a client-credentials and a delegated call. | fixed in `1efb211` |
| R1-4 | P2 | standards | stacks/fastapi/managed/api/app/core/oidc.py:402 | GR-LOG-004 | `oidc_introspection_failed: %s` puts variable data in the message, so the event is `log_message`; the cause should go to `extra`. | fixed in `1efb211` |
| R1-5 | P2 | standards | stacks/fastapi/managed/api/scripts/dev_token.py:74 | GR-SEC-004 | `--new-client-key` prints a private JWK to stdout; the runbook uses it for a staging key. | fixed in `1efb211` |
| R1-6 | P2 | standards | stacks/fastapi/managed/api/app/core/oidc_client.py:174 | – | Discovery is fetched in three places (`KeySetCache.fetch`, `Discovery`, `TokenSource.token_endpoint`). | fixed in `1efb211` |
| R1-7 | P2 | standards | stacks/fastapi/managed/api/app/core/oidc.py:415 | – | The 1024-entry bound of the introspection cache has no test. | fixed in `1efb211` |
| R1-8 | P2 | spec | stacks/fastapi/managed/api/tests/test_oidc_client.py:111 | AC US1/3 | No test shows that a call through the factory with a refused assertion never reaches the upstream. | fixed in `1efb211` |
| R1-9 | P2 | spec | stacks/fastapi/managed/api/tests/test_idp_manifest.py:58 | AC US4/2 | A manifest outside its schema fails without naming the schema `.factory/schemas/idp.schema.json`. | fixed in `1efb211` |
| R1-10 | P3 | standards | stacks/fastapi/managed/api/app/core/oidc_client.py:81 | – | `identity()` repeats the missing-variable check of `oidc.check()` in other words. | fixed in `1efb211` |
| R1-11 | P3 | standards | stacks/fastapi/managed/api/app/core/oidc_client.py:185 | – | A runtime `assert` narrows a type; `fetch()` resolves the token endpoint twice. | fixed in `1efb211` |
| R1-12 | P3 | spec | specs/304-service-to-service-auth/plan.md:191 | – | The plan says the interop workflow has a path filter and cites GR-AUTH-007/008 in step names; it has neither. | fixed in `1efb211` |

Verdict: blocked

## Round 2 – 2026-12-08 – `1efb211`

Axes: spec, standards

Reviewers: subagent, claude-opus-5-5

| ID | Severity | Axis | Location | Cites | Finding | Status |
|---|---|---|---|---|---|---|
| R2-1 | P1 | standards | stacks/fastapi/managed/api/app/core/oidc_client.py:209 | Spec Edge Cases | The `ValueError` half of the token endpoint's error handling (a 200 answer that is not JSON, discovery without `token_endpoint`) and a real transport error are still untested; the "unreachable" case returns a 503. | fixed in `086d3e2` |
| R2-2 | P2 | standards | stacks/fastapi/managed/api/tests/test_oidc_client.py:148 | GR-LOG-003 | The log check reads only the formatted message; a token leaking through `extra` would pass. | fixed in `086d3e2` |
| R2-3 | P3 | standards | scripts/tests/test_check_upstreams.py:87 | – | The hint names GR-AUTH-007 and GR-AUTH-008 on every refusal, so the tests' and the golden mutation's ID checks pass for any refusal. | fixed in `086d3e2` |

Verdict: blocked

## Round 3 – 2026-12-08 – `086d3e2`

Axes: spec, standards

Reviewers: subagent, claude-opus-5-5

| ID | Severity | Axis | Location | Cites | Finding | Status |
|---|---|---|---|---|---|---|
| R3-1 | P3 | spec | scripts/ci/check_upstreams.py:59 | – | plan.md §4 still says `check_upstreams.py` is unchanged; it now picks the GR-AUTH-007 and GR-AUTH-008 hints from the validator's output. | carried: R4-1 |

Verdict: pass with remarks

## Round 4 – 2026-12-08 – `e2034e0`

Escalated: Zgoda na rundę 4–5: przeniesienie runbooka

Scope: narrow

Axes: spec, standards

Reviewers: subagent, claude-opus-5-5

| ID | Severity | Axis | Location | Cites | Finding | Status |
|---|---|---|---|---|---|---|
| R4-1 | P3 | spec | scripts/ci/check_upstreams.py:59 | – | plan.md §4 still says `check_upstreams.py` is unchanged; it now picks the GR-AUTH-007 and GR-AUTH-008 hints from the validator's output. | open |

Verdict: pass with remarks
