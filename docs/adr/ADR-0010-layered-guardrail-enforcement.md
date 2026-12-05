---
status: accepted
date: 2026-11-28
decision-date: 2026-11-28
deciders: Adam Dąbkowski
supersedes:
superseded-by:
---
# ADR-0010 Layered guardrail enforcement

## Context and Problem Statement
The first design described what guardrails look like, but not where and by whom
they are enforced. Instructions to an agent guarantee nothing: Spec Kit extensions
provide no always-on instructions (spec-kit#4200) and Copilot hooks are in preview.

## Decision Drivers
- a guarantee independent of the agent and the IDE
- early detection (plan) and hard gates (CI, merge)
- an audit trail

## Considered Options
1. Six layers, and a `must` guardrail requires an automated CI check
2. No CI check required (review is enough)

## Decision Outcome
Chosen option: "1".

| Layer | Mechanism |
|---|---|
| L1 context | `AGENTS.md` + rules / instructions |
| L2 plan | Constitution Check + guardrail checklist |
| L3 hooks | agent hooks (Claude; not reliable in Copilot) |
| L4 review | standards reviewer |
| L5 CI | automated check |
| L6 merge | required checks + CODEOWNERS |

A `must` guardrail must have a check in CI.

### Consequences
- Good: the pull request description lists the guardrail IDs checked in CI.
- Good: the standards reviewer rejects a `must` guardrail without a CI check.
- Bad: the checks cost maintenance.

### Confirmation
In the pilot every `must` guardrail has a CI check; an injected violation (for
example a secret in code, a log entry without `trace_id`) blocks the merge.

## Pros and Cons of the Options

### 1. Six layers, `must` = CI check
- Good: a hard guarantee in L5–L6.
- Good: the agent is the first line.
- Bad: every `must` guardrail needs a check to be built.

### 2. No CI check required
- Good: simpler.
- Bad: no guarantee.

## More Information
- Migrated from vault:ADR-0013 (accepted 2026-11-28; summarised in ADR-0001).
- Refined by ADR-0016 ("Enforcement"): coverage script for `MUST` rules; checks
  cite the rule ID; L6 does not exist on GitHub Free, where merging goes through
  the merge train (ADR-0002).
- Related: constitution VI; ADR-0008 (hooks are an extra layer).
