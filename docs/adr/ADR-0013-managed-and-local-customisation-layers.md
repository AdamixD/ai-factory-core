---
status: accepted
date: 2026-11-28
decision-date: 2026-11-28
deciders: Adam Dąbkowski
supersedes:
superseded-by:
---
# ADR-0013 Product customisation layers – managed and local

## Context and Problem Statement
A product must be able to add its own skills, agents and standards that an update
from core never overwrites, while core keeps control over `must` rules.

## Decision Drivers
- product work is never overwritten
- core controls `must` rules
- local skills work in both Claude Code and Copilot

## Considered Options
1. Managed + local layers
2. Local may override everything

## Decision Outcome
Chosen option: "1".

| Element | Decision |
|---|---|
| Managed | from core, prefix `af-`, written only according to `.factory/manifest.json` with SHA-256 hashes |
| Local | `.factory/local/` (`skills/`, `standards/`, `agents/`), IDs `LOC-<PRODUCT>-NNN`, rendered by the generator into both tools' formats; never touched by sync |
| Conflict | a locally changed managed file becomes a conflict in the sync pull request |
| Instruction files | a block `AI-FACTORY:BEGIN/END` in `AGENTS.md` / `CLAUDE.md`; text outside it is local |
| Spec Kit templates | local overrides through `.specify/templates/overrides/` |
| Precedence | a `must` rule is waived only by a product ADR with `waives:` approved by core CODEOWNERS; a `should` rule may be overridden (`overrides:`) |
| Promotion | local → core through a pull request to core |

### Consequences
- Good: a product extends core without the risk of being overwritten.
- Bad: the manifest and prefix validation must be built.

### Confirmation
A core CI test: a sync on a fixture product with a local skill and a changed
managed file overwrites neither.

## Pros and Cons of the Options

### 1. Managed + local
- Good: safe updates.
- Good: clear precedence.
- Bad: the manifest and prefix validation must be built.

### 2. Local overrides everything
- Good: freedom.
- Bad: standards drift.

## More Information
- Migrated from vault:ADR-0017 (accepted 2026-11-28; summarised in ADR-0001).
- Related: ADR-0005 (sync pull request), ADR-0008 (generated instruction files),
  ADR-0016 (policies; until the exception register exists, an exception is a
  product ADR).
