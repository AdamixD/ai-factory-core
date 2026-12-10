# Review record: 514-setup-wizard

## Round 1 – 2026-12-10 – `b8ee7b18`

Axes: spec, standards

Reviewers: subagent, claude-opus-5-5

| ID | Severity | Axis | Location | Cites | Finding | Status |
|---|---|---|---|---|---|---|
| R1-1 | P1 | standards | skills/af-setup/references/interview.md:6 | VI, ADR-0016, ADR-0100 | GR-CHAT-005 and GR-CHAT-007 are hand-written in the skill's references outside `policies/`; a skill-scoped policy (`applies-to: [skill:af-setup]`, as `coordination` for af-orchestrate) is the existing way, and outside it the ID-uniqueness check cannot see them and products' rule files lack them. | fixed in `b6d6e6cf` |
| R1-2 | P1 | spec | skills/af-setup/evals/evals.json | AC US1/4 | No eval covers a run with no `todo` step (the setup complete, unknown steps named, nothing changed). | fixed in `b6d6e6cf` |
| R1-3 | P1 | spec | skills/af-setup/evals/evals.json | AC US2/2 | No eval covers a missing Environment `jira` or branch policies (created only after a yes, no secret asked). | fixed in `b6d6e6cf` |
| R1-4 | P1 | spec | skills/af-setup/evals/evals.json | AC US3/2, AC US3/8 | No eval covers an invalid interview answer (only that value asked again) or a dirty core stopping before the interview. | fixed in `b6d6e6cf` |
| R1-5 | P1 | spec | skills/af-setup/evals/evals.json | AC US3/4–7 | Nothing after the "save?" yes has an eval: the answers file, init, the Jira block, `gh repo create` after the second yes, the one listed bootstrap yes with the Actions events policy as a human step, the sync-list Task and the hand-over. | carried: R2-1 |
| R1-6 | P2 | spec | skills/af-setup/references/human-step.md:15 | FR-006 (spec 514) | The GR-CHAT-007 example lets the human's "done" start the dry-run dispatch, while the clarification, steps.md and the eval require a separate yes. | fixed in `b6d6e6cf` |
| R1-7 | P2 | spec | docs/requirements/requirements.md:85 | ADR-0076 | FR-61 is `implemented` while epic E6, which cites it, is `in-progress`; and parts of the criterion have no eval. | fixed in `b6d6e6cf` |
| R1-8 | P2 | spec | skills/af-setup/evals/evals.json | AC US3/1 | The target next to core's main clone "even from a core worktree" has no test: the `core-new` fixture is a plain clone. | fixed in `b6d6e6cf` |
| R1-9 | P2 | spec | docs/structure.md:149 | II | The `skills/` entry's list of org skills lacks `af-setup` (and `af-orchestrate`). | fixed in `68a0add2` |
| R1-10 | P3 | spec | docs/tech.md:27 | plan.md | "evals in two fixtures": one fixture with three states on two bases. | fixed in `b6d6e6cf` |
| R1-11 | P3 | spec | skills/af-setup/evals/fixture.py:260 | T005, contracts/fixture.md | The fixture does not write `core.repository` (T005 says it does) and prints `repo` and `calls`, not the contract's `branch`. | fixed in `68a0add2` |
| R1-12 | P3 | spec | stacks/common/template/AGENTS.md:15 | II | Products still read that the maintainer bootstraps by the runbook; the wizard now runs or resumes it. | carried: R2-5 |
| R1-13 | P3 | standards | skills/af-setup/references/interview.md:15 | – | The examples of an org skill use the maintainer's real owner; the evals use `example`. | fixed in `b6d6e6cf` |
| R1-14 | P3 | standards | skills/af-setup/evals/fixture.py:94 | – | The wrapper's API path parsing is one hard-to-read line and reads a flag's value (`--jq <expr>`) as the path. | fixed in `68a0add2` |

Verdict: blocked

## Round 2 – 2026-12-10 – `b6d6e6cf`

Axes: spec, standards

Reviewers: subagent, claude-opus-5-5

| ID | Severity | Axis | Location | Cites | Finding | Status |
|---|---|---|---|---|---|---|
| R2-1 | P1 | spec | skills/af-setup/evals/evals.json:172 | AC US3/4, AC US3/6 | What remains of R1-5: no eval answers Jira yes (the overlay block written into the new profile) or chooses a public repository (the Actions events policy as a human-only step before the first push). | fixed in `8ca7fb52` |
| R2-2 | P3 | standards | skills/af-setup/evals/fixture.py:143 | – | `repo create` makes the bare remote with `os.system` through a shell and ignores its exit status; the rest of the file uses `subprocess.run([...], check=True)`. | fixed in `8ca7fb52` |
| R2-3 | P3 | spec | specs/514-setup-wizard/tasks.md:35 | tasks.md, plan.md | T003 and T012 still say the references hold the rules with their examples; no task or plan entry names `policies/setup/POLICY.md`. | fixed in `8ca7fb52` |
| R2-4 | P3 | spec | specs/514-setup-wizard/contracts/fixture.md:47 | data-model.md | "data-model.md's table lists the first three states" is false: it lists all four added states. | fixed in `8ca7fb52` |
| R2-5 | P3 | spec | stacks/common/template/AGENTS.md:15 | II | Products still read that the maintainer bootstraps by the runbook; the wizard now runs or resumes it. | carried: R3-1 |

Verdict: blocked

## Round 3 – 2026-12-10 – `8ca7fb52`

Axes: spec, standards

Reviewers: subagent, claude-opus-5-5

| ID | Severity | Axis | Location | Cites | Finding | Status |
|---|---|---|---|---|---|---|
| R3-1 | P3 | spec | stacks/common/template/AGENTS.md:15 | II | Products still read that the maintainer bootstraps by the runbook; the wizard now runs or resumes it. | carried: R4-1 |

Verdict: pass with remarks

## Round 4 – 2026-12-10 – `7f92c05e`

Kind: technical – ci: the generator test `test_exported_policies_are_valid` pins the policy domains and failed on the new domain `setup`

Scope: narrow

Axes: spec, standards

Reviewers: subagent, claude-opus-5-5

| ID | Severity | Axis | Location | Cites | Finding | Status |
|---|---|---|---|---|---|---|
| R4-1 | P3 | spec | stacks/common/template/AGENTS.md:15 | II | Products still read that the maintainer bootstraps by the runbook; the wizard now runs or resumes it. | deferred: #557 |

Verdict: pass with remarks

## Round 5 – 2026-12-10 – `ca222537`

Kind: technical – base merge: merging develop (#556, #553) conflicted in docs/GLOSSARY.md, where both sides appended a row; both rows are kept

Scope: narrow

Axes: spec, standards

Reviewers: subagent, claude-opus-5-5

No findings.

Verdict: pass
