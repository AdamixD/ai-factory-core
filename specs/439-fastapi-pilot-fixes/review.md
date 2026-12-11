# Review record: 439-fastapi-pilot-fixes

## Round 1 – 2026-12-10 – `406156d`

Axes: spec, standards

Reviewers: subagent, claude-opus-5-5

| ID | Severity | Axis | Location | Cites | Finding | Status |
|---|---|---|---|---|---|---|
| R1-1 | P1 | spec | specs/439-fastapi-pilot-fixes/spec.md:30 | FR-005 | The grilling's answers are not in the spec: Clarifications holds a placeholder comment, while FR-005 and plan.md defer to "as decided at the grilling"; the checklist's note says FR-005 depends on the unrecorded answer. | fixed in `27d81fc` |
| R1-2 | P1 | spec | stacks/fastapi/template/idp/local.json:103 | AC US2/4 | The `local-ping` user personas get a `name`, but nothing tests or records that a `local-ping` token carries it (the template smoke runs only `local-entra`), nor that the `service` persona's token has none; T008 "under both local profiles" is unchecked with no result. | fixed in `d93de0b` |
| R1-3 | P2 | spec | stacks/fastapi/managed/api/tests/test_oidc_smoke.py:516 | AC US1/1 | No recorded run shows the issuer-backed smoke test passing with renamed personas and other roles, the story's Independent Test and SC-001. | fixed in `d93de0b` |
| R1-4 | P2 | spec | specs/439-fastapi-pilot-fixes/tasks.md:5 | I | No task is marked done although the diff carries T001–T007; T008 has no record that it ran. | fixed in `0184df1` |
| R1-5 | P3 | standards | stacks/fastapi/managed/api/app/core/jsontypes.py:8 | – | One line of the rewrapped module docstring has 136 characters; the rest is wrapped near 100. | fixed in `d93de0b` |
| R1-6 | P3 | standards | stacks/fastapi/managed/api/tests/test_oidc_smoke.py:121 | – | The route function `smoke` inside the test shadows the module-level skip marker `smoke` that decorates the same test. | fixed in `d93de0b` |
| R1-7 | P3 | standards | stacks/fastapi/managed/api/tests/test_oidc_smoke.py:267 | – | The "no named user" manifest is made by replacing the text `"Auditor"` with `null` in the serialised JSON, which depends on no other string being `Auditor`. | fixed in `d93de0b` |
| R1-8 | P3 | spec | stacks/fastapi/managed/api/tests/test_jsontypes.py:213 | AC US3/1 | The `date_type` error is asserted for an integer, a date-time string and a `datetime`, not for `null` or a float, and the FastAPI test checks only the status. | fixed in `d93de0b` |
| R1-9 | P3 | spec | stacks/fastapi/managed/api/tests/test_oidc_smoke.py:479 | tasks.md T004 | The edge case "a persona whose roles claim is a single string … not chosen" has no case in `own_manifest`. | fixed in `d93de0b` |

Verdict: blocked

## Round 2 – 2026-12-10 – `0184df1`

Axes: spec, standards

Reviewers: subagent, claude-opus-5-5

| ID | Severity | Axis | Location | Cites | Finding | Status |
|---|---|---|---|---|---|---|
| R2-1 | P1 | spec | stacks/fastapi/managed/api/tests/contract/conftest.py:3 | FR-005 | FR-005 now requires the managed conftest to say that the override lifts the limit only for gate 3's client and that the product's own test proves the limit and its 429; its docstring says neither. | fixed in `203a069` |
| R2-2 | P3 | standards | stacks/fastapi/managed/api/tests/test_oidc_smoke.py:240 | – | `own_manifest`'s docstring says that without `named` no user has a name, but `nobody` and `solo` keep theirs; only the users with a role lose them. | fixed in `203a069` |
| R2-3 | P3 | standards | stacks/fastapi/managed/api/tests/test_oidc_smoke.py:262 | – | The comment `# later` on the `approver` mapping does not say that it is a named user listed after `auditor` to prove the manifest's order. | fixed in `203a069` |
| R2-4 | P3 | standards | stacks/fastapi/stack.yaml:88 | – | The `local-ping` smoke step builds `OIDC_ISSUER` with an inline `sed` over `.env`; without a matching line the variable is empty with no message pointing at `.env`. | fixed in `203a069` |

Verdict: blocked

## Round 3 – 2026-12-10 – `203a069`

Axes: spec, standards

Reviewers: subagent, claude-opus-5-5

No findings.

Verdict: pass
