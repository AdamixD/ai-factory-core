# Review record: 417-triage-intake-new-issue

## Round 1 – 2026-12-09 – `b89462c`

Axes: spec, standards

Reviewers: subagent, claude-opus-5-5

| ID | Severity | Axis | Location | Cites | Finding | Status |
|---|---|---|---|---|---|---|
| R1-1 | P1 | spec | skills/af-triage/evals/evals.json:98 | AC US1/2 | No eval covers an intake issue without the maintainer's yes (nothing created, commented, closed or retyped); both intake evals give the yes. | open |
| R1-2 | P2 | spec | skills/af-triage/evals/evals.json:115 | FR-004, FR-005 | The failed create, the product intake whose defect is in a part core owns, and the already closed intake issue have no eval or test. | open |
| R1-3 | P2 | spec | docs/requirements/requirements.md:76 | plan.md "Design" | FR-52 has phase `F1`; the plan says `F4`, as its sibling FR-50 of epic E8. | open |
| R1-4 | P3 | standards | skills/af-triage/SKILL.md:21 | – | Step 1 keeps a 107-character line after the rewrap. | open |
| R1-5 | P3 | standards | skills/af-roadmap/evals/fixture/gh_stub.py:217 | – | `issue comment` and `issue close` share one hard-to-follow branch (reason computed for comment, body file forced empty for close, the missing-body refusal after the append). | open |
| R1-6 | P3 | standards | scripts/tests/test_gh_stub.py:175 | – | The test requires the stub to refuse `--reason duplicate`, which recent `gh` may accept; drop it or note the omission in the stub. | open |
| R1-7 | P3 | spec | specs/417-triage-intake-new-issue/spec.md:203 | III | Sources lists FR-47 as `proposed (CR-014)`; the register has it `implemented`. | open |

Verdict: blocked
