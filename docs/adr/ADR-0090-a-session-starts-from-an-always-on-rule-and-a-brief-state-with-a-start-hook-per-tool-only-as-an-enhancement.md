---
status: accepted
date: 2026-12-10
decision-date: 2026-12-10
deciders: Adam Dąbkowski
supersedes:
superseded-by:
refines: ADR-0033
---
# ADR-0090 A session starts from an always-on rule and a brief state, with a start hook per tool only as an enhancement

## Context and Problem Statement
The router `af-factory` reads the state with `python3 scripts/factory_status.py --json` and
names the next step (FR-04, ADR-0033). Today a session reaches it only because `AGENTS.md`
tells the agent to start every session with the `af-factory` skill (core's "Start every
session" section, and the product template `stacks/common/template/AGENTS.md`); no hook runs at
the session start in either tool.

Both tools have a start hook: Claude Code's `SessionStart` injects its stdout or
`hookSpecificOutput.additionalContext`, Copilot's `sessionStart` (`.github/hooks/*.json`)
injects a JSON `additionalContext`. The output formats differ. On the maintainer's Copilot
Business organisation, repository hooks are skipped (`ChatHooks = false`, ADR-0086), and
Copilot has no default agent per repository, so a session cannot be made to start as a chosen
agent from the repository.

How does a session in either tool begin with the state and the next step?

## Decision Drivers
- The same start in both tools, including where hooks do not run.
- The state comes from the repository, never from the chat history (ADR-0033).
- One script for the state; tool differences only in a thin output adapter.
- A human always knows how to get back to the guided path.

## Considered Options
1. The floor in both tools is the always-on rule in `AGENTS.md` plus a brief state from
   `factory_status.py`; a start hook per tool injects the same brief where hooks run.
2. Start hooks as the mechanism (Claude `SessionStart`, Copilot `sessionStart`), the rule
   only as a note.
3. A separate entry alias `/af` in front of `/af-factory`.

## Decision Outcome
Chosen option: "1", because it works in the organisation that skips repository hooks and
still uses the hook where it runs.

- **Floor (both tools).** `AGENTS.md` (core and the product template) keeps an always-on
  rule: the first answer of a session runs the router, says where things stand and the next
  step, and tells the human that `/af-factory`, or the word "menu", brings the guided path
  back. The router treats "menu" as a plain "what next".
- **Brief state.** `factory_status.py --brief` prints a short text summary for people and
  hooks (stage, current epic, branch, step, the next skill or command, closed gates);
  `--format claude|copilot` wraps the same text for the tool's start hook (Claude:
  `hookSpecificOutput.additionalContext`; Copilot: `{"additionalContext": …}`). `--json`
  stays the router's input.
- **Start hooks (enhancement).** The Claude target adds a `SessionStart` hook and the Copilot
  target writes `.github/hooks/af-session.json` with `sessionStart`, both calling
  `factory_status.py --brief --format <tool>`. A hook failure or a skipped hook changes
  nothing: the floor still applies. No hook auto-submits a first prompt (`type: "prompt"`).
- **Entry.** `/af-factory` stays the one entry in both tools; there is no `/af` alias.
- User hooks or a Copilot plugin installed by a setup step are not part of this decision
  (ADR-0088).

### Consequences
- Good: the same start everywhere; the guided path does not depend on the organisation's hook
  policy.
- Good: one script, two thin adapters; the hook adds context without a tool call where it runs.
- Bad: where hooks are skipped, the first answer costs a router call, and an agent may
  ignore the rule; the human's "menu" or `/af-factory` is the recovery.
- Bad: `/af-factory` is longer to type than `/af`.

### Confirmation
- Tests of `factory_status.py` cover `--brief` and both `--format` outputs.
- T-64 checks `sessionStart` from `.github/hooks` in VS Code where hooks run; the pilot T-69
  checks the start without hooks.
- The CI init smoke asserts the start hooks in the generated files of each target.

## Pros and Cons of the Options

### 1. Always-on rule and brief state, hooks as enhancement
- Good: works with and without hooks; one source of the state.
- Bad: relies on the agent following an instruction where hooks are off.

### 2. Start hooks as the mechanism
- Good: deterministic where hooks run.
- Bad: does nothing in the maintainer's organisation (`ChatHooks = false`); two hook formats
  to keep in step.

### 3. An `/af` alias
- Good: shorter.
- Bad: a second name for one skill; skills cannot load one another portably, so the alias
  duplicates the router's text or drifts from it.

## More Information
- Refines ADR-0033: the router's state also has a brief form for the session start.
- Related: FR-04, FR-58; ADR-0086, ADR-0087, ADR-0088; roadmap US-44, T-64, T-69.
- Sources (read 2026-12-10): VS Code hooks https://code.visualstudio.com/docs/agent-customization/hooks,
  GitHub hooks configuration https://docs.github.com/en/copilot/reference/hooks-configuration,
  Claude Code hooks https://code.claude.com/docs/en/hooks.
