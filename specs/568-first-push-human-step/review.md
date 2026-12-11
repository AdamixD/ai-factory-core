# Review record: 568-first-push-human-step

## Round 1 – 2026-12-11 – `01cfc906`

Axes: spec, standards

Reviewers: subagent, claude-opus-5-5

| ID | Severity | Axis | Location | Cites | Finding | Status |
|---|---|---|---|---|---|---|
| R1-1 | P1 | spec | skills/af-setup/evals/evals.json:172 | AC US1/2, FR-004 | No eval covers step 5's success path (both branches on the remote → fetch, then steps 6–7 without a second yes): `pl-new-product-full` answers "Zrobione." without a push and `pl-new-product-public-jira` ends when the command is given. | open |
| R1-2 | P2 | spec | skills/af-setup/evals/evals.json:196 | AC US1/4 | Only half of AC US1/4 is covered: no eval starts in a product in step `bootstrap` whose remote lacks the branches to show that "continue the setup" resumes at step 5. | open |
| R1-3 | P2 | spec, standards | skills/af-setup/references/steps.md:23 | FR-011, ADR-0088 | Row 5 tells the agent "your deny rules refuse any push to `develop` or `main`", which is true only in Claude Code; in Copilot the guard lets the creation through, as the SKILL.md Gotcha and `docs/tech.md` say. | open |
| R1-4 | P2 | standards | stacks/common/template/docs/runbooks/bootstrap.md:10 | ADR-0042, ADR-0088 | The template runbook says twice (intro and step 5) that an agent's deny rules refuse the first push, false for Copilot, contradicting `docs/tech.md`'s guard row; it reaches every product. | open |
| R1-5 | P3 | spec | skills/af-setup/SKILL.md:81 | tasks.md T003 | "Approval and workers" only drops "the push" from the gated list; it does not name the first push as the human's own action as T003 asks. | open |
| R1-6 | P3 | spec | skills/af-setup/evals/evals.json:192 | AC US1/1 | No expectation of `pl-new-product-full` checks that the reply says the agent may not push `main` or `develop`. | open |
| R1-7 | P3 | spec | skills/af-setup/references/human-step.md:12 | plan.md | `human-step.md` changes but plan.md's structure and no task name it. | open |
| R1-8 | P3 | spec | skills/af-setup/evals/fixture.py:31 | plan.md | The fixture's docstring changes although plan.md says the fixture is unchanged and no task names it. | open |

Verdict: blocked
