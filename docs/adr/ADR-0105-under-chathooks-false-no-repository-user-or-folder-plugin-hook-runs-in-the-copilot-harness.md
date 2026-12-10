---
status: accepted
date: 2026-12-10
decision-date: 2026-12-10
deciders: Adam Dąbkowski
supersedes:
superseded-by:
refines: ADR-0086, ADR-0088
---
# ADR-0105 Under `ChatHooks = false` no repository, user or folder-plugin hook runs in the Copilot harness

## Context and Problem Statement
ADR-0086 and ADR-0088 record the maintainer's Copilot Business policy `ChatHooks = false` and
state that it skips repository and custom-agent hooks while "user hooks and hooks of plugins
loaded from a folder still run". ADR-0088 weighs AI Factory hooks delivered as user hooks or as
a folder plugin (option 3) on that basis and rejects them.

T-64 (2026-12-10, VS Code 1.150.0, Copilot runtime 1.0.122, Windows;
`docs/runbooks/copilot-harness-test.md`, T2, T5, T6) found otherwise:
- "Developer: Policy Diagnostics", Agent Host Policy Readiness: "Copilot sessions skip repository,
  user, plugin and custom agent hooks, but still run hooks set by Copilot managed policy and the
  hooks of plugins it requires";
- Customizations → Hooks lists the repository hooks of `.github/hooks` and the user hooks of
  `~/.copilot/hooks` as "Won't run", and does not list the `SessionStart` hook of
  `.claude/settings.json`;
- no probe hook wrote its marker in any session.

Which hooks can core count on in a Copilot session under this policy?

## Decision Drivers
- Accepted ADRs state facts that hold (constitution II); a wrong fact must not mislead a later
  decision.
- No workaround of an organisation's policy (ADR-0088).

## Considered Options
1. Record the correction in a refining ADR; no decision changes.
2. Leave ADR-0086 and ADR-0088 as they are; the runbook alone holds the fact.

## Decision Outcome
Chosen option: "1", because a reader of ADR-0086 and ADR-0088 reaches the correction through the
index ("Refined by").

- **The fact.** Under `ChatHooks = false` the Copilot harness runs only hooks set by the Copilot
  managed policy and the hooks of plugins that policy requires. Repository hooks
  (`.github/hooks`, custom-agent hooks), user hooks (`~/.copilot/hooks`) and hooks of plugins a
  user loads from a folder do not run. `.claude/settings.json` hooks are not read by the harness
  at all (T-64, T2).
- **No decision changes.** ADR-0088 already rejected user hooks and folder plugins; option 3 is
  now also unavailable, not only unwanted. The floor of ADR-0090 and the guarantee of ADR-0088
  never counted on a hook, and the Copilot hook files of US-44 stay an enhancement for
  organisations that allow hooks.
- **Re-check.** A change of the policy or a repeat of the T-64 runbook updates this ADR.

### Consequences
- Good: ADR-0086 and ADR-0088 no longer mislead through an unchecked statement.
- Bad: one more ADR for a correction of fact.

### Confirmation
- The T-64 runbook records the evidence; a repeat after a policy change confirms or supersedes
  this ADR.

## Pros and Cons of the Options

### 1. A refining ADR
- Good: reachable from the corrected ADRs through the index.
- Bad: an ADR without a new decision.

### 2. The runbook only
- Good: nothing new in `docs/adr/`.
- Bad: the accepted ADRs keep a false statement with no pointer to the correction.

## More Information
- Refines ADR-0086 and ADR-0088 (which hooks the policy skips).
- Related: FR-58; ADR-0090, ADR-0103; roadmap T-64, US-44.
- Sources: `docs/runbooks/copilot-harness-test.md` (T-64, 2026-12-10).
