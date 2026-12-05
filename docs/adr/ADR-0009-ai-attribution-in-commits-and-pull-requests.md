---
status: superseded
date: 2026-11-28
decision-date: 2026-11-28
deciders: Adam Dąbkowski
supersedes:
superseded-by: ADR-0018
---
# ADR-0009 AI attribution in commits and pull requests

## Context and Problem Statement
ai-blueprint forbids AI attribution in commits, while Claude Code adds
`Co-Authored-By` by default. The organisation needs one policy for all AI Factory
repositories; it already has commits co-authored by Copilot.

## Decision Drivers
- transparency about where code comes from
- organisation and client requirements
- consistency

## Considered Options
1. Attribution on (`Co-Authored-By` + pull request footer), enforced by commitlint
2. Attribution off
3. A technical trailer `Agent: <tool>/<model>` instead of a co-author

## Decision Outcome
Chosen option: "1". Commits made with an agent carry a `Co-Authored-By` trailer;
pull requests carry a footer naming the tool. commitlint checks the policy.

### Consequences
- Good: uniform history and an audit trail of agent work.
- Bad: some organisations do not want attribution.

### Confirmation
commitlint checks the policy in CI (roadmap F1.8).

## Pros and Cons of the Options

### 1. Attribution on
- Good: transparency, audit.
- Bad: some organisations do not want it.

### 2. Attribution off
- Good: clean history.
- Bad: no trace of agent work.

### 3. Technical trailer
- Good: audit without "authorship".
- Bad: non-standard.

## More Information
- Migrated from vault:ADR-0012 (accepted 2026-11-28; summarised in ADR-0001).
- Related: constitution VIII; ADR-0006 (Conventional Commits with the issue number).
