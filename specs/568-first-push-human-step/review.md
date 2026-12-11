# Review record: 568-first-push-human-step

## Round 1 – 2026-12-11 – `01cfc906`

Axes: spec, standards

Reviewers: subagent, claude-opus-5-5

| ID | Severity | Axis | Location | Cites | Finding | Status |
|---|---|---|---|---|---|---|
| R1-1 | P1 | spec | skills/af-setup/evals/evals.json:172 | AC US1/2, FR-004 | No eval covers step 5's success path (both branches on the remote → fetch, then steps 6–7 without a second yes): `pl-new-product-full` answers "Zrobione." without a push and `pl-new-product-public-jira` ends when the command is given. | fixed in `9e88a87c` |
| R1-2 | P2 | spec | skills/af-setup/evals/evals.json:196 | AC US1/4 | Only half of AC US1/4 is covered: no eval starts in a product in step `bootstrap` whose remote lacks the branches to show that "continue the setup" resumes at step 5. | fixed in `9e88a87c` |
| R1-3 | P2 | spec, standards | skills/af-setup/references/steps.md:23 | FR-011, ADR-0088 | Row 5 tells the agent "your deny rules refuse any push to `develop` or `main`", which is true only in Claude Code; in Copilot the guard lets the creation through, as the SKILL.md Gotcha and `docs/tech.md` say. | fixed in `9e88a87c` |
| R1-4 | P2 | standards | stacks/common/template/docs/runbooks/bootstrap.md:10 | ADR-0042, ADR-0088 | The template runbook says twice (intro and step 5) that an agent's deny rules refuse the first push, false for Copilot, contradicting `docs/tech.md`'s guard row; it reaches every product. | fixed in `9e88a87c` |
| R1-5 | P3 | spec | skills/af-setup/SKILL.md:81 | tasks.md T003 | "Approval and workers" only drops "the push" from the gated list; it does not name the first push as the human's own action as T003 asks. | fixed in `9e88a87c` |
| R1-6 | P3 | spec | skills/af-setup/evals/evals.json:192 | AC US1/1 | No expectation of `pl-new-product-full` checks that the reply says the agent may not push `main` or `develop`. | fixed in `9e88a87c` |
| R1-7 | P3 | spec | skills/af-setup/references/human-step.md:12 | plan.md | `human-step.md` changes but plan.md's structure and no task name it. | fixed in `9e88a87c` |
| R1-8 | P3 | spec | skills/af-setup/evals/fixture.py:31 | plan.md | The fixture's docstring changes although plan.md says the fixture is unchanged and no task names it. | fixed in `9e88a87c` |

Verdict: blocked

## Round 2 – 2026-12-11 – `9e88a87c`

Axes: spec, standards

Reviewers: subagent, claude-opus-5-5

| ID | Severity | Axis | Location | Cites | Finding | Status |
|---|---|---|---|---|---|---|
| R2-1 | P2 | standards | skills/af-setup/references/steps.md:23 | ADR-0088, GR-GIT-004 | "In Claude Code the deny rules refuse it" is wrong for the row's own command `git -C <target> push …`: the deny patterns match `git push …` prefixes only, and Claude Code runs the same guard that lets the creation through; in both targets only the rule keeps the push the human's. | fixed in `e4b9f52d` |
| R2-2 | P3 | spec | specs/568-first-push-human-step/spec.md:172 | plan.md | The Assumptions still say the eval fixture cannot push for the human, while the new state `core-new-pushed` does so through its `git` shim. | fixed in `e4b9f52d` |
| R2-3 | P3 | spec | skills/af-setup/evals/fixture.py:25 | AC US1/4 | The state `bootstrap` claims the router reports step `bootstrap`, but `assert_setup` checks only the setup list, not the step. | fixed in `e4b9f52d` |
| R2-4 | P3 | standards | stacks/common/template/docs/runbooks/bootstrap.md:75 | ADR-0088 | Step 5 says the Claude Code deny rules refuse "any push" to `develop`/`main`; ADR-0088 records forms they miss, and the guard that lets the creation through runs in Claude Code too. | fixed in `e4b9f52d` |

Verdict: pass with remarks

## Round 3 – 2026-12-11 – `e4b9f52d`

Axes: spec, standards

Reviewers: subagent, claude-opus-5-5

| ID | Severity | Axis | Location | Cites | Finding | Status |
|---|---|---|---|---|---|---|
| R3-1 | P3 | spec | docs/tech.md:797 | FR-011 | The docs now say Claude Code's deny rules catch only the plain `git push … develop main` (so af-setup's text is what stops `git -C <target> push …` in both targets), while FR-011 (spec.md:153) and the Q7 clarification still describe the gap as Copilot-only. | deferred: #583 |
| R3-2 | P3 | standards | skills/af-setup/evals/fixture.py:333 | – | The router-step check parses `done.stdout` twice more after the `try` block already parsed it; parse once and reuse. | deferred: #583 |

Verdict: pass with remarks
