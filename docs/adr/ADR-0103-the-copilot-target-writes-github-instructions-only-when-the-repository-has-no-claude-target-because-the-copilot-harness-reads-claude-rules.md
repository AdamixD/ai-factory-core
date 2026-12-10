---
status: proposed
date: 2026-12-10
decision-date:
deciders: Adam Dąbkowski
supersedes:
superseded-by:
refines: ADR-0086, ADR-0087, ADR-0088
---
# ADR-0103 The Copilot target writes `.github/instructions` only when the repository has no Claude target, because the Copilot harness reads `.claude/rules`

## Context and Problem Statement
ADR-0087 has the `copilot` target write `.github/skills/af-*`, `.github/instructions/af-*` and
`.github/agents/af-*` beside the Claude files, and relies only on locations the Copilot harness
documents. It notes that T-64 may show the harness reading some `.claude/*` files directly, and
that narrowing the target then takes a new ADR.

T-64 (2026-12-10, VS Code 1.150.0, Copilot runtime 1.0.122, Windows;
`docs/runbooks/copilot-harness-test.md`) showed in a product with both agents:
- the harness reads `CLAUDE.md` (and resolves its `@AGENTS.md`), `.claude/rules` (with `paths`),
  `.claude/skills` and `.claude/agents`, beside `AGENTS.md` and the `.github` files;
- skills and agents are merged by name, the `.github` copy wins, and nothing is duplicated;
- instructions are not merged: every always-on rule (`af-git`, `af-secrets`) is in the context
  twice in full, from `.github/instructions` and from `.claude/rules`, and every path-scoped rule
  is listed twice (once per format);
- `AGENTS.md` is in the context twice: directly and through `@AGENTS.md` in `CLAUDE.md`.

Every Copilot session in such a repository pays the duplicated rules and `AGENTS.md` in context.
What does the Copilot target write when the Claude target runs too, and what about `CLAUDE.md`?

## Decision Drivers
- No duplicated instructions in a Copilot session (context budget, no conflicting copies after a
  partial update).
- One source of truth (ADR-0008); generated files stay checked (FR-44).
- A product with only `agents: [copilot]` keeps working.
- Claude Code keeps reading exactly what it reads today.
- Prefer what the harness does in a verified run over what it documents, but keep the check.

## Considered Options
1. Keep ADR-0087 as is: both sets of instructions; accept the duplication.
2. With `claude` among the agents, the Copilot target writes no `.github/instructions/af-*`;
   with `agents: [copilot]` alone it writes them. Skills and agents stay in both targets.
3. Option 2, and also stop generating `CLAUDE.md` so that `AGENTS.md` is read once.

## Decision Outcome
Chosen option: "2", because it removes the duplicated rules, the larger and recurring cost,
without touching what Claude Code reads.

- **Instructions.** The Copilot target writes `.github/instructions/af-<domain>.instructions.md`
  only when the profile's `agents` does not list `claude`. With both, the Copilot harness gets the
  rules from `.claude/rules/af-<domain>.md` (always-on rules in full, path-scoped rules by
  `paths`), which T-64 verified. `factory sync --check` and product sync treat the
  `.github/instructions/af-*` files of a repository with both agents as orphans and remove them.
- **Skills and agents unchanged.** `.github/skills/af-*` and `.github/agents/af-*` stay: the
  `.github` copy wins its name in Copilot, so nothing is duplicated, and only `.github/agents`
  carries the Copilot fields (`include-custom-instructions`, the mapped tool names; ADR-0091).
- **`CLAUDE.md` stays.** `AGENTS.md` reaches a Copilot session twice; dropping `CLAUDE.md`
  depends on Claude Code reading `AGENTS.md` without it, which no test of core covers. A later ADR
  may change it after such a test.
- **Hooks (a factual correction of ADR-0086 and ADR-0088).** Under `ChatHooks = false` the
  Copilot harness skips repository, user, plugin and custom-agent hooks; only hooks set by the
  Copilot managed policy and the hooks of plugins that policy requires run ("Developer: Policy
  Diagnostics", readiness report; T-64: every hook file listed as "Won't run", user hooks in
  `~/.copilot/hooks` included). ADR-0086 and ADR-0088 say user hooks and hooks of plugins loaded
  from a folder still run; they do not. No decision changes: ADR-0088 already rejected user hooks
  and folder plugins, and the floor of ADR-0090 and the guarantee of ADR-0088 never counted on a
  hook. The Copilot hook files of US-44 stay an enhancement for organisations that allow hooks.
- **Implementation.** A follow-up E6 item changes the Copilot target, its tests and the CI init
  smoke; this ADR changes no generated file by itself.
- **Re-check.** The pilot T-69 and a repeat of the T-64 runbook after a VS Code release that
  changes instruction loading confirm that the harness still reads `.claude/rules`; if it stops,
  this ADR is superseded and option 1 returns.

### Consequences
- Good: one copy of every rule in a Copilot session; fewer generated files in products with both
  agents.
- Good: Claude Code is unaffected.
- Bad: the Copilot path depends on an undocumented behaviour of the harness (reading
  `.claude/rules`); a silent change in VS Code would drop the rules from Copilot sessions until a
  re-check finds it.
- Bad: `AGENTS.md` is still in a Copilot session twice.
- Bad: a product sync after this change removes `.github/instructions/af-*` from products with
  both agents (a breaking-change signal for products, ADR-0074).

### Confirmation
- Generator tests: with `agents: [claude, copilot]` no `.github/instructions/af-*` is written and
  existing ones are orphans; with `agents: [copilot]` they are written.
- The CI init smoke asserts both cases.
- The pilot T-69 sees the rules once in a Copilot session.

## Pros and Cons of the Options

### 1. Keep both sets
- Good: rests only on documented locations.
- Bad: every always-on rule twice in every Copilot session; two copies to keep in step.

### 2. No `.github/instructions` beside a Claude target
- Good: one copy; nothing else changes.
- Bad: relies on verified but undocumented reading of `.claude/rules`.

### 3. Also drop `CLAUDE.md`
- Good: `AGENTS.md` once in both tools.
- Bad: changes what Claude Code reads; unverified in core.

## More Information
- Refines ADR-0087 (the Copilot outputs when both targets run); corrects a fact in ADR-0086 and
  ADR-0088 (which hooks the policy skips).
- Related: FR-44, FR-58; ADR-0008, ADR-0017, ADR-0074, ADR-0090, ADR-0091, ADR-0104; roadmap T-64, US-44, T-69.
- Sources: `docs/runbooks/copilot-harness-test.md` (T-64, 2026-12-10).
