---
status: accepted
date: 2026-12-10
decision-date: 2026-12-10
deciders: Adam Dąbkowski
supersedes:
superseded-by:
refines: ADR-0008
---
# ADR-0086 VS Code work runs in the Copilot harness, and core artefacts use no Local-only features

## Context and Problem Statement
ADR-0008 chose one set of skills and instructions for Claude Code and GitHub Copilot, but the
Copilot half was never built: `factory sync` has only the Claude target (ADR-0017, ADR-0029,
`generator/factory/targets/__init__.py`), and CR-011 narrowed FR-03 to Claude Code as FR-44.
The maintainer made Copilot support a top priority on 2026-12-10 (epic E6).

Since VS Code 1.143 a chat session in VS Code runs in one of several **agent harnesses**:
- **Copilot** – the default; the Copilot SDK runtime shared with Copilot CLI. It reads
  `AGENTS.md`, `.github/skills`, `.github/instructions`, `.github/agents` and `.github/hooks`;
  whether it reads `CLAUDE.md`, `.claude/rules`, `.claude/skills` and `.claude/agents` is not
  documented for VS Code.
- **Claude** – the Claude Agent SDK inside VS Code; it reads every Claude Code artefact
  (`CLAUDE.md`, `.claude/*`, Claude hooks). Labelled experimental or preview.
- **Local** – the old extension-host harness, deprecated since VS Code 1.146 and removed in
  February 2027. Handoffs (`handoffs`), the subagent allowlist (`agents`), `argument-hint`,
  prompt files (`.github/prompts/*.prompt.md`) and the `chat.use*` file switches exist only here.

On the maintainer's Copilot Business organisation (VS Code 1.149, "Developer: Policy
Diagnostics", 2026-12-10) the policy "Editor preview features" is off. The diagnostics show
`Claude3PIntegration = false` and `ChatHooks = false`, both from the account: the Claude
harness is disabled, and repository and custom-agent hooks are skipped (user hooks and hooks of
plugins loaded from a folder still run). The organisation sets the default model to `auto`; users can still pick a model, a subagent's model and the effort (corrected 2026-12-10, #473).

Which VS Code harness does core build for, and which of its features may core's generated
artefacts rely on?

## Decision Drivers
- Path parity: every step of the process can be taken in VS Code; differences are comfort
  (cards, buttons), not capability (FR-58).
- Only features that will survive: nothing that is removed with the Local harness.
- Works on the organisation's Copilot Business policy as it is today, without an exception
  from the administrator.
- One source of truth (ADR-0008).

## Considered Options
1. The Copilot harness is the one first-class VS Code target; core artefacts use no
   Local-only feature; the Claude harness in VS Code is not a parity path.
2. The Claude harness in VS Code as the parity path (VS Code as a window onto the Claude Code
   artefacts), the Copilot target later.
3. Target the Local harness, which reads both `.github/*` and `.claude/*` today.

## Decision Outcome
Chosen option: "1", because it is the only harness that runs on the organisation's policy today
and that stays supported, and it needs no feature the policy turns off.

- **Target.** Core builds for the VS Code **Copilot harness** (the same runtime as Copilot CLI).
  The generated Copilot files (ADR-0087) and every skill and agent written in core are checked
  against what this harness reads.
- **No Local-only features.** No core source or generated file uses `handoffs`, the `agents`
  allowlist, `argument-hint`, prompt files, or a `chat.use*` switch, and no skill tells a human
  to turn one on. The next step is offered in text (a question in the last line) or with the
  harness's `ask_user` tool, not with handoff buttons.
- **Claude harness in VS Code.** Not a parity path and not tested by core. It returns only
  through a new ADR, after the organisation allows it (the policy "Editor preview features", or
  the partner agent Claude and `vscode.allowedHarnesses`).
- **No repository hooks on the critical path.** Because the organisation skips repository
  hooks, every step works without them; a hook is an enhancement where it runs (ADR-0088,
  ADR-0090).

### Consequences
- Good: the Copilot path works for the maintainer's organisation now, without asking the
  administrator for an exception.
- Good: no work is lost when the Local harness is removed in February 2027.
- Bad: core builds and keeps a second set of generated files (ADR-0087) instead of reusing the
  Claude artefacts through the Claude harness.
- Bad: Copilot loses comfort Claude Code has: no handoff buttons, no default agent per
  repository, no hooks in this organisation; the entry is `/af-factory` (ADR-0090).
- Bad: many Copilot harness facts come from the Copilot CLI changelog and the VS Code source,
  not from documentation; the empirical test T-64 confirms them before the target is built.

### Confirmation
- T-64 (the empirical test in VS Code) records which artefacts the Copilot harness reads.
- Review of every E6 item checks that no source or generated file uses a Local-only feature.
- The pilot T-69 takes one product item through the whole path in the Copilot harness.

## Pros and Cons of the Options

### 1. Copilot harness, no Local-only features
- Good: runs on today's policy; supported going forward; the same runtime as Copilot CLI and
  the cloud agent.
- Bad: a generated target to build and test; facts partly undocumented.

### 2. Claude harness in VS Code
- Good: the cheapest parity: every Claude artefact, hook and the question cards work as in
  Claude Code.
- Bad: disabled by the organisation's policy (`Claude3PIntegration = false`); experimental;
  parity would depend on each organisation's administrator.

### 3. Local harness
- Good: reads `.claude/*` and `.github/*` today; handoffs and subagent allowlists.
- Bad: deprecated and removed in February 2027; everything built on it is lost.

## More Information
- Refines ADR-0008: the Copilot half of the decision is delivered through the Copilot harness.
- Related: FR-44 (Claude target, unchanged), FR-58 (Copilot parity), ADR-0087 to ADR-0091;
  roadmap E6, T-64, T-69.
- Sources (read 2026-12-10): VS Code agent harnesses
  https://code.visualstudio.com/docs/agents/run/agent-harnesses, custom agent file reference
  https://code.visualstudio.com/docs/agents/reference/custom-agent-file-reference, enterprise AI
  settings https://code.visualstudio.com/docs/enterprise/manage-ai-settings, Copilot CLI
  changelog https://github.com/github/copilot-cli/blob/main/changelog.md.
