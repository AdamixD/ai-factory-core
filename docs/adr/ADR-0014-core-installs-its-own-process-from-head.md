---
status: accepted
date: 2026-11-28
decision-date: 2026-11-28
deciders: Adam Dąbkowski
supersedes:
superseded-by:
---
# ADR-0014 Core installs its own process from the current HEAD

## Context and Problem Statement
ai-factory-core is itself a product and needs the full set (`.specify/`,
`.claude/`, `.github/skills`, `AGENTS.md`, `.factory/`), not only source
directories. From which version of core does core install its own process?

## Decision Drivers
- dogfooding: changes take effect at once
- risk of locking itself out

## Considered Options
1. From the last release (`factory.lock`)
2. From the current HEAD

## Decision Outcome
Chosen option: "2" (owner's choice).

### Consequences
- Good: core tests its own changes fastest.
- Bad: a broken change can block the process needed to fix it. Mitigation:
  `factory sync --from <last tag>` as a recovery procedure, and a test on a fixture
  product in CI before merge.

### Confirmation
The recovery procedure is documented in core `docs/` and tested in F1.

## Pros and Cons of the Options

### 1. From the last release
- Good: a broken skill on HEAD does not break the process.
- Bad: changes take effect only after a release.

### 2. From the current HEAD
- Good: immediate feedback from core's own process.
- Bad: a broken change can block the process that fixes it.

## More Information
- Migrated from vault:ADR-0018 (accepted 2026-11-28; summarised in ADR-0001).
- Runbook: `docs/runbooks/self-install-recovery.md`.
- Related: constitution I; ADR-0005 (distribution in core).
