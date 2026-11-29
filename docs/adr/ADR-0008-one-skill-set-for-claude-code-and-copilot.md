---
status: accepted
date: 2026-11-28
decision-date: 2026-11-28
deciders: Adam Dąbkowski
supersedes:
superseded-by:
---
# ADR-0008 One set of skills and instructions for Claude Code and GitHub Copilot

## Context and Problem Statement
Developers use Claude Code or VS Code with GitHub Copilot. The agentskills.io
skill format is shared, but the tools differ:
- VS Code reads `.github/skills` (and, per part of its documentation, also
  `.claude/skills` – to be verified);
- Copilot and Claude Code read `AGENTS.md` (Claude only when there is no
  `CLAUDE.md`);
- scoped instructions use `applyTo` (Copilot) and `paths` (Claude);
- Copilot hooks are in preview; Copilot prompt files are being retired
  (February 2027).

How is one process delivered to both tools?

## Decision Drivers
- one source of truth
- no silent loading failures
- context cost
- testable in both tools

## Considered Options
1. Source in core `skills/` (tool-neutral language) + a generator into
   `.claude/skills`, `.github/skills`, `AGENTS.md` (canonical), a thin `CLAUDE.md`,
   `.github/instructions`, `.claude/rules`; `skills-ref validate` in CI
2. Claude Code only
3. Hand-maintained copies

## Decision Outcome
Chosen option: "1".

| Element | Decision |
|---|---|
| Instructions | `AGENTS.md` is canonical. `CLAUDE.md` is thin (`@AGENTS.md` + Claude differences); `.github/copilot-instructions.md` briefly points to `AGENTS.md`. All three are generated from core with a managed block and a local section (ADR-0013) |
| Skills and agents | one source in core (`skills/`, `agents/`), written tool-neutrally. The generator produces `.claude/skills` + `.github/skills` and `.claude/agents` + `.github/agents`. CI validates the format (skills-ref) and that copies match the source |
| Spec Kit | both the Claude and the Copilot integrations are installed in one repository (`--force`). Extension commands register only for the default integration, so the generator copies them as skills for the other tool (to verify in PoC F1.2) |
| Hooks | the organisation disables "Editor preview features" and Copilot hooks are in preview, so they do not run in Copilot. Claude hooks are an extra layer only; enforcement happens in CI (ADR-0010) |

### Consequences
- Good: the same process regardless of the IDE.
- Bad: runtime guardrails (hooks) work only partly in Copilot; enforcement is in CI.
- Bad: a generator has to be built (F1.5).

### Confirmation
Smoke test: the same three skills load and run in Claude Code and in Copilot
(VS Code) in a test repository.

## Pros and Cons of the Options

### 1. Source in core + generator + CI validation
- Good: no manual duplication.
- Good: validation.
- Bad: a generator to build.

### 2. Claude Code only
- Good: simple.
- Bad: excludes Copilot.

### 3. Hand-maintained copies
- Good: no tooling.
- Bad: copies drift.

## More Information
- Migrated from vault:ADR-0008 (accepted 2026-11-28, three separate decisions;
  summarised in ADR-0001).
- Refined by ADR-0016 (generator targets, one rules file per domain).
- Related: constitution V; ADR-0005 (Spec Kit integrations).
