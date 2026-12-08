---
status: accepted
date: 2026-11-30
decision-date: 2026-11-30
deciders: Adam Dąbkowski
supersedes:
superseded-by:
refines: ADR-0008, ADR-0017, ADR-0020, ADR-0026
---
# ADR-0029 Tool-neutral agent sources and the Claude agents target

## Context and Problem Statement
ADR-0008 plans one source of agents in core (`agents/`), generated into
`.claude/agents` and `.github/agents`. `factory sync` v0 (ADR-0020) emits only
rules and skills. F1.4 PR 3 (`af-reviewer`) and F1.6 PR 5 (Impeccable `critique`
in a `reviewer-ui` subagent, ADR-0015) need agents.

Skills have a standard and a validator (Agent Skills, skills-ref); agents do not.
Claude Code (v2.1.332) and GitHub Copilot define different frontmatter, with
different tool and model names, and Claude Code skips an invalid agent file
without an error (research in `specs/052-agent-target/research.md`).

What is an agent source, and how does sync emit and check it?

## Decision Drivers
- One source readable by both tools (ADR-0008).
- No silent loading failures: sync, not the agent, rejects a broken file.
- One selection rule for everything sync distributes (ADR-0026).
- No new dependency and no code for fields no agent uses yet.

## Considered Options
1. A closed tool-neutral field set, byte copy, validation in the generator
2. A neutral set plus `claude:` / `copilot:` blocks flattened per target
3. The Claude format as the source (any Claude field), mapped to Copilot in F2.5

## Decision Outcome
Chosen option: "1", because the same file then loads in Claude Code and in VS Code
(which reads `.claude/agents/` and maps Claude tool names), and tool-specific
blocks can be added when an agent needs one.

- **Source.** One file per agent, `agents/af-<name>.md`: YAML frontmatter and a
  Markdown body, the agent's prompt. Output `.claude/agents/af-<name>.md`, a byte
  copy of the source.
- **Fields.** Only `name`, `description`, `tools`, `skills`, `metadata`:
  - `name` equals the file name without `.md`, starts with `af-`, kebab-case;
  - `description` is a non-empty string; the body is non-empty and at most
    30,000 characters (Copilot's limit);
  - `tools` is a comma-separated string of `Read`, `Edit`, `Write`, `Grep`,
    `Glob`, `Bash`, `WebFetch`, `WebSearch`, `TodoWrite` (Claude names that
    Copilot accepts as aliases); without it the agent gets every tool;
  - `skills` lists 1–32 `af-*` skills, each selected for the same repository;
  - `metadata` maps strings to strings; `metadata.scope` uses the ADR-0026
    grammar, default `org`.
  `model` is not allowed: an agent inherits the session's model, because model
  names differ between the tools.
- **Errors.** Any other field, invalid YAML or a broken rule fails sync with the
  file named; nothing is written.
- **Ownership.** Sync owns `.claude/agents/af-*`: it rewrites them, removes
  orphans and never touches other files there. `--check` (CI `Generated files`)
  covers them.
- **Copilot.** `.github/agents` stays in F2.5, which decides whether VS Code
  reading `.claude/agents/` is enough or Copilot needs its own copies.

### Consequences
- Good: F1.4 PR 3 and F1.6 PR 5 add an agent with one file.
- Good: a typo in a source fails CI instead of silently dropping the agent.
- Bad: Claude-only settings (`permissionMode`, `maxTurns`, `effort`, hooks) are
  unavailable until a tool-specific block is decided.
- Bad: Claude Code's subagent tool (`Agent`) is not in the tool list, because its
  Copilot alias is documented under an older name; an agent cannot start
  subagents in v0.

### Confirmation
- `generator/tests/test_agents.py`: selection, every validation rule, `--check`
  and orphans.
- `uv run generator/factory_sync.py --check` in core CI.
- F1.4 PR 3 loads a generated agent in Claude Code.

## Pros and Cons of the Options

### 1. Closed neutral set, byte copy
- Good: one file, both tools, little code.
- Bad: no tool-specific settings yet.

### 2. Neutral set plus tool blocks
- Good: full use of each tool.
- Bad: a rendering step and a field mapping for fields no agent needs today.

### 3. Claude format as the source
- Good: every Claude feature at once.
- Bad: the source is no longer neutral (ADR-0008); the Copilot mapping is
  undocumented for most fields.

## More Information
- Accepted by the maintainer on 2026-11-30 (issue #55) after the implementation
  merged in #54.
- Issue #52, spec `specs/052-agent-target/`; decisions by the maintainer in
  feature grilling on 2026-11-30.
- Refines ADR-0008, ADR-0017, ADR-0020 and ADR-0026; does not supersede them.
- Claude Code subagents: https://code.claude.com/docs/en/sub-agents (v2.1.332,
  checked 2026-11-30); Copilot custom agents:
  https://docs.github.com/en/copilot/reference/custom-agents-configuration.
