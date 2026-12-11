---
status: accepted
date: 2026-12-10
decision-date: 2026-12-10
deciders: Adam Dąbkowski
supersedes:
superseded-by:
refines: ADR-0029, ADR-0030
---
# ADR-0091 Workers are portable agents that may delegate, and still work without nested agents

## Context and Problem Statement
Core's agents are tool-neutral sources `agents/af-<name>.md` (ADR-0029): `name`,
`description`, `tools` from a list of Claude names (`Read`, `Edit`, `Write`, `Grep`, `Glob`,
`Bash`, `WebFetch`, `WebSearch`, `TodoWrite`), `skills` and `metadata`; no `model`. The only
agent today, `af-reviewer`, is started by `af-code-review` once per axis (ADR-0030) and relies on
its `skills:` being preloaded; skills name tool paths such as `.claude/...`.

A guided session has a lead the human talks to and workers that may delegate to helpers of their
own. The tools differ:
- Claude Code: a subagent with the `Agent` tool may delegate up to three levels below the main
  conversation.
- Copilot harness (the Copilot CLI runtime): subagents through its `task` tool; nested
  delegation to a depth of 4 by default per the CLI changelog, not documented or verified for
  VS Code; a subagent does not receive the repository's instructions (`AGENTS.md`) unless the
  agent sets `include-custom-instructions: true`; whether VS Code forwards that field is not
  documented.
- The maintainer's organisation sets the default model to `auto`; users can still pick a model,
  a subagent's model and the effort (corrected 2026-12-10, #473).
- Copilot's terminal allowlist lives in user settings, not in the repository; a prompt that no
  one can approve in a background session is cancelled (VS Code 1.148).

How are workers and the skills that start them written so that they run in both tools?

## Decision Drivers
- One agent source for both tools (ADR-0008, ADR-0029).
- Correct results without nested delegation, which is unverified in VS Code.
- A worker sees the repository's rules in both tools.
- No dependency on a `model` field whose handling in the Copilot harness is unverified (T-64)
  (corrected 2026-12-10, #473).

## Considered Options
1. Portable workers: the delegation tool allowed in `tools`, `include-custom-instructions`
   added by the Copilot target, no `model`, skills that describe delegation neutrally and work
   flat.
2. Workers that require nested delegation, with per-tool variants of the skills.
3. No workers in Copilot: the lead does all the work in one session.

## Decision Outcome
Chosen option: "1", because it keeps one source and gives the same result in both tools,
using delegation where it is available.

- **Delegation tool.** `tools` in an agent source may name `Agent`; the Claude target writes it
  as is, the Copilot target maps it to `agent`. An agent without `Agent` in `tools` cannot
  delegate.
- **Repository instructions.** The Copilot target writes `include-custom-instructions: true`
  into every `.github/agents/af-*.agent.md` (ADR-0087). Until T-64 shows that VS Code honours
  it, an agent's body names the checks it needs itself (for `af-reviewer`, an explicit
  checklist instead of relying on preloaded skills).
- **No `model`.** Agents still inherit the session's model (ADR-0029); the field returns only
  through a new ADR after T-64 shows it is honoured under the organisation's policy.
- **Neutral skills.** Skills describe delegation by intent, not by tool: "start the
  `af-reviewer` agent for each axis; when the tool cannot run agents in parallel, run them one
  after another". No skill names `Agent`, `task` or `runSubagent`, or a path inside the
  directories a tool installs into (`.claude/skills`, `.claude/agents`, `.claude/rules`,
  `.github/skills`, `.github/agents`, `.github/instructions`, `.github/hooks`); a skill's own
  files are named relative to the skill, and other repository files (for example
  `.github/pull_request_template.md`) relative to the repository root.
- **Flat first.** A skill's result never depends on delegation deeper than one level: a worker
  that cannot start a helper does the helper's step itself or returns it to the lead. Nesting is
  an enhancement.
- **Approvals.** The repository cannot pre-approve Copilot terminal commands; the product
  setup (T-66) adds the human's one-time VS Code step (the approvals mode and allowlist in user
  settings), and a skill that starts background workers says that an unapproved command stops
  them.

### Consequences
- Good: `af-code-review` and future workers run in both tools from one source.
- Good: no dependency on an unverified nesting depth or on a per-agent `model` field the Copilot
  harness may not honour (T-64) (corrected 2026-12-10, #473).
- Bad: flat runs are slower and use the lead's context more than nested workers would.
- Bad: agent bodies grow where they cannot rely on preloaded skills or forwarded instructions.

### Confirmation
- Generator tests: `Agent` maps to `agent`, and `include-custom-instructions: true` is in every
  Copilot agent file; `model` is still refused.
- Review of T-65 checks that no skill names a tool-specific delegation tool or a path inside a
  tool's install directories.
- T-64 tests three levels of delegation and the instructions a subagent sees in VS Code; the
  pilot T-69 runs `af-code-review` in Copilot.

## Pros and Cons of the Options

### 1. Portable workers
- Good: one source; correct with or without nesting.
- Bad: delegation is a best effort; some text in agent bodies is duplicated from skills.

### 2. Workers that require nesting
- Good: the full strategy of lead, workers and helpers.
- Bad: unverified in VS Code; per-tool variants break one source.

### 3. No workers in Copilot
- Good: simplest.
- Bad: the review axes run in one context; two different processes per tool.

## More Information
- Refines ADR-0029 (the allowed tool `Agent`, the Copilot-only field) and ADR-0030 (how the
  reviewers are started).
- Related: FR-58; ADR-0086, ADR-0087; roadmap T-64, T-65, T-66, T-69.
- Sources (read 2026-12-10): Claude Code subagents https://code.claude.com/docs/en/sub-agents,
  VS Code custom agents
  https://code.visualstudio.com/docs/agents/reference/custom-agent-file-reference, Copilot CLI
  changelog https://github.com/github/copilot-cli/blob/main/changelog.md.
