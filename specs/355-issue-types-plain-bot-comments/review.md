# Review record: 355-issue-types-plain-bot-comments

## Round 1 – 2026-12-08 – `acd2859`

Axes: spec, standards

Reviewers: subagent, claude-opus-5-5

| ID | Severity | Axis | Location | Cites | Finding | Status |
|---|---|---|---|---|---|---|
| R1-1 | P1 | spec | stacks/common/template/docs/runbooks/bootstrap.md:55 | FR-002 | The product bootstrap runbook core ships files its issue with `gh issue create` without `--type` and does not point to "Filing an issue" (US2 independent test). | fixed in `4dfc588` |
| R1-2 | P1 | standards | scripts/tests/test_fastapi_skill_drift.py | FR-005 | No test shows that the sync issue body and the skill-drift issue title and body carry no process IDs or commit prefix; only the sync pull request body is tested. | fixed in `4dfc588` |
| R1-3 | P2 | spec | .github/workflows/ci.yml:174 | ADR-0072 | The comment above the `Issue type` job (also `stacks/common/managed/ci.yml:91`) still says an untyped issue passes. | fixed in `4dfc588` |
| R1-4 | P2 | spec | specs/355-issue-types-plain-bot-comments/spec.md:175 | AC US4/1 | SC-002 ("two lines below the marker") contradicts Clarification Q1 and US4 scenario 1 (heading, gate line, record line). | fixed in `4dfc588` |
| R1-5 | P3 | standards | scripts/ci/check_issue_type.py:62 | – | No test covers a repository whose issue types are all disabled (the `select(.isEnabled)` filter runs in `gh --jq`, which the fake skips). | fixed in `4dfc588` |
| R1-6 | P3 | spec | specs/355-issue-types-plain-bot-comments/spec.md:111 | tasks.md | US4's acceptance scenarios are numbered 1, 4, 5, 2, 3. | fixed in `4dfc588` |
| R1-7 | P3 | spec | docs/adr/ADR-0072-bot-texts-without-process-ids-and-an-issue-without-a-type-fails-ci-where-the-owner-has-types.md:62 | ADR-0072 | Garbled sentence "the skill-drift issue of and `scripts/fastapi_skill_drift.py`". | fixed in `4dfc588` |

Verdict: blocked

## Round 2 – 2026-12-08 – `4dfc588`

Axes: spec, standards

Reviewers: subagent, claude-opus-5-5

| ID | Severity | Axis | Location | Cites | Finding | Status |
|---|---|---|---|---|---|---|
| R2-1 | P3 | standards | scripts/tests/test_check_issue_type.py:110 | – | The disabled-types test ends by asserting exit 1 on the stub's enabled types, which repeats another test; its docstring says gh's jq evaluates the filter while the test runs the system `jq`. | open |

Verdict: pass with remarks

## Round 3 – 2026-12-08 – `9e7a749`

Kind: technical – base merge: develop fe5e701 conflicted in docs/roadmap.md and doubled the ADR index table, resolved to develop's rows plus T-38 and ADR-0072 with its refines field and Refined by cells.

Scope: narrow

Axes: spec, standards

Reviewers: subagent, claude-opus-5-5

No findings.

Verdict: pass
