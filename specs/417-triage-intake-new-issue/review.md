# Review record: 417-triage-intake-new-issue

## Round 1 – 2026-12-09 – `b89462c`

Axes: spec, standards

Reviewers: subagent, claude-opus-5-5

| ID | Severity | Axis | Location | Cites | Finding | Status |
|---|---|---|---|---|---|---|
| R1-1 | P1 | spec | skills/af-triage/evals/evals.json:98 | AC US1/2 | No eval covers an intake issue without the maintainer's yes (nothing created, commented, closed or retyped); both intake evals give the yes. | fixed in `193def7` |
| R1-2 | P2 | spec | skills/af-triage/evals/evals.json:115 | FR-004, FR-005 | The failed create, the product intake whose defect is in a part core owns, and the already closed intake issue have no eval or test. | carried: R2-1 |
| R1-3 | P2 | spec | docs/requirements/requirements.md:76 | plan.md "Design" | FR-52 has phase `F1`; the plan says `F4`, as its sibling FR-50 of epic E8. | fixed in `193def7` |
| R1-4 | P3 | standards | skills/af-triage/SKILL.md:21 | – | Step 1 keeps a 107-character line after the rewrap. | fixed in `193def7` |
| R1-5 | P3 | standards | skills/af-roadmap/evals/fixture/gh_stub.py:217 | – | `issue comment` and `issue close` share one hard-to-follow branch (reason computed for comment, body file forced empty for close, the missing-body refusal after the append). | fixed in `193def7` |
| R1-6 | P3 | standards | scripts/tests/test_gh_stub.py:175 | – | The test requires the stub to refuse `--reason duplicate`, which recent `gh` may accept; drop it or note the omission in the stub. | fixed in `193def7` |
| R1-7 | P3 | spec | specs/417-triage-intake-new-issue/spec.md:203 | III | Sources lists FR-47 as `proposed (CR-014)`; the register has it `implemented`. | fixed in `193def7` |

Verdict: blocked

## Round 2 – 2026-12-09 – `193def7`

Axes: spec, standards

Reviewers: subagent, claude-opus-5-5

| ID | Severity | Axis | Location | Cites | Finding | Status |
|---|---|---|---|---|---|---|
| R2-1 | P2 | spec | skills/af-triage/evals/evals.json:115 | FR-005 | A product's intake issue whose defect is in a part core owns still has no eval or test (the failed create and the closed intake are now covered). | fixed in `1bca2b2` |
| R2-2 | P2 | standards | skills/af-roadmap/evals/fixture/gh_stub.py:15 | – | The stub's `fail` list also covers `issue comment` and `issue close`, but no test or eval uses that; only a failing create is tested. | fixed in `1bca2b2` |
| R2-3 | P3 | standards | skills/af-roadmap/evals/fixture/gh_stub.py:79 | – | `read_body` serves only `issue comment`; `issue create` keeps its own copy of the body logic. | fixed in `1bca2b2` |
| R2-4 | P3 | standards | skills/af-roadmap/evals/fixture/gh_stub.py:151 | – | The HTTP 502 failure is built in two places; one `fail` branch before the issue commands would do. | fixed in `1bca2b2` |
| R2-5 | P3 | spec | skills/af-roadmap/evals/fixture/gh_stub.py:14 | plan.md "Design" | The stub's `fail` list and the three new evals are not named in `plan.md` or `tasks.md`; the plan still says two cases. | fixed in `1bca2b2` |

Verdict: pass with remarks

## Round 3 – 2026-12-09 – `1bca2b2`

Axes: spec, standards

Reviewers: subagent, claude-opus-5-5

| ID | Severity | Axis | Location | Cites | Finding | Status |
|---|---|---|---|---|---|---|
| R3-1 | P2 | standards | skills/af-triage/evals/evals.json:178 | – | The stub ignores `--repo`: a Bug filed in core lands in the product's issue list with a product URL, so `en-intake-core-defect` can tell the two apart only by the flag in `calls.log`. | fixed in `1cb1f2b` |
| R3-2 | P3 | spec | specs/417-triage-intake-new-issue/plan.md:74 | plan.md "Design" | The shared "Expectations" sentence says every intake eval has `From #11`, a comment and a close; wrong for the core-defect, no-yes, closed and failed-create cases. | fixed in `1cb1f2b` |
| R3-3 | P3 | standards | skills/af-triage/evals/evals.json:178 | – | The planted defect uses `str.replace` on an exact line; if core rewrites it, the setup silently plants nothing. | fixed in `1cb1f2b` |

Verdict: pass with remarks

## Round 4 – 2026-12-09 – `1cb1f2b`

Escalated: Zrób jeszcze jedną rundę review i spróbuj naprawić, jeśli się nie uda to jeśli to nic pilnego to utwórz task

Scope: narrow

Axes: spec, standards

Reviewers: subagent, claude-opus-5-5

| ID | Severity | Axis | Location | Cites | Finding | Status |
|---|---|---|---|---|---|---|
| R4-1 | P2 | standards | skills/af-roadmap/evals/fixture/gh_stub.py:168 | – | `issue create --repo <other> --parent …` is refused and changes nothing, but no test covers that refusal; only the successful create in another repository is tested. | deferred: #425 |

Verdict: pass with remarks

## Round 5 – 2026-12-09 – `7d79aed`

Kind: technical – ci: CI Roadmap refused the deprecated FR-27 in the FR column of the done epic E1

Scope: narrow

Axes: spec, standards

Reviewers: subagent, claude-opus-5-5

| ID | Severity | Axis | Location | Cites | Finding | Status |
|---|---|---|---|---|---|---|
| R5-1 | P3 | spec | docs/roadmap.md:64 | plan.md "Design" | E1's FR column now names FR-52, but neither `plan.md` nor `tasks.md` names that row, and the plan still calls US-39 FR-52's only item. | deferred: #425 |

Verdict: pass with remarks
