# Review record: 514-setup-wizard

## Round 1 – 2026-12-10 – `b8ee7b18`

Axes: spec, standards

Reviewers: subagent, claude-opus-5-5

| ID | Severity | Axis | Location | Cites | Finding | Status |
|---|---|---|---|---|---|---|
| R1-1 | P1 | standards | skills/af-setup/references/interview.md:6 | VI, ADR-0016, ADR-0100 | GR-CHAT-005 and GR-CHAT-007 are hand-written in the skill's references outside `policies/`; a skill-scoped policy (`applies-to: [skill:af-setup]`, as `coordination` for af-orchestrate) is the existing way, and outside it the ID-uniqueness check cannot see them and products' rule files lack them. | open |
| R1-2 | P1 | spec | skills/af-setup/evals/evals.json | AC US1/4 | No eval covers a run with no `todo` step (the setup complete, unknown steps named, nothing changed). | open |
| R1-3 | P1 | spec | skills/af-setup/evals/evals.json | AC US2/2 | No eval covers a missing Environment `jira` or branch policies (created only after a yes, no secret asked). | open |
| R1-4 | P1 | spec | skills/af-setup/evals/evals.json | AC US3/2, AC US3/8 | No eval covers an invalid interview answer (only that value asked again) or a dirty core stopping before the interview. | open |
| R1-5 | P1 | spec | skills/af-setup/evals/evals.json | AC US3/4–7 | Nothing after the "save?" yes has an eval: the answers file, init, the Jira block, `gh repo create` after the second yes, the one listed bootstrap yes with the Actions events policy as a human step, the sync-list Task and the hand-over. | open |
| R1-6 | P2 | spec | skills/af-setup/references/human-step.md:15 | FR-006 (spec 514) | The GR-CHAT-007 example lets the human's "done" start the dry-run dispatch, while the clarification, steps.md and the eval require a separate yes. | open |
| R1-7 | P2 | spec | docs/requirements/requirements.md:85 | ADR-0076 | FR-61 is `implemented` while epic E6, which cites it, is `in-progress`; and parts of the criterion have no eval. | open |
| R1-8 | P2 | spec | skills/af-setup/evals/evals.json | AC US3/1 | The target next to core's main clone "even from a core worktree" has no test: the `core-new` fixture is a plain clone. | open |
| R1-9 | P2 | spec | docs/structure.md:149 | II | The `skills/` entry's list of org skills lacks `af-setup` (and `af-orchestrate`). | open |
| R1-10 | P3 | spec | docs/tech.md:27 | plan.md | "evals in two fixtures": one fixture with three states on two bases. | open |
| R1-11 | P3 | spec | skills/af-setup/evals/fixture.py:260 | T005, contracts/fixture.md | The fixture does not write `core.repository` (T005 says it does) and prints `repo` and `calls`, not the contract's `branch`. | open |
| R1-12 | P3 | spec | stacks/common/template/AGENTS.md:15 | II | Products still read that the maintainer bootstraps by the runbook; the wizard now runs or resumes it. | open |
| R1-13 | P3 | standards | skills/af-setup/references/interview.md:15 | – | The examples of an org skill use the maintainer's real owner; the evals use `example`. | open |
| R1-14 | P3 | standards | skills/af-setup/evals/fixture.py:94 | – | The wrapper's API path parsing is one hard-to-read line and reads a flag's value (`--jq <expr>`) as the path. | open |

Verdict: blocked
