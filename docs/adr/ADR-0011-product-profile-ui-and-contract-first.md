---
status: superseded
date: 2026-11-28
decision-date: 2026-11-28
deciders: Adam Dąbkowski
supersedes:
superseded-by: ADR-0047
---
# ADR-0011 Product profile – UI and contract-first for services

## Context and Problem Statement
Not every AI Factory product has a UI (for example ai-factory-report-service). UI
stages, UI skills and Playwright in a product without a UI only use context and
add needless gates.

## Decision Drivers
- fewer tokens and gates for services
- the same process shape with and without UI
- an early mock for consumers

## Considered Options
1. A profile in `.factory/factory.yaml` (`stack`, `ui: none|full`,
   `api: none|provider|consumer`); `ui: none` skips the UI prototype and UI skills
   and adds a Contract stage instead (OpenAPI design-first + a local mock for
   consumers)
2. Only skip the UI stage

## Decision Outcome
Chosen option: "1".

### Consequences
- Good: the bundle per profile installs only the skills it needs.
- Bad: the profile must be updated when a product gains a UI (a product ADR).

### Confirmation
report-service in the pilot: no UI skills in context; consumers build on the mock
before the implementation exists.

## Pros and Cons of the Options

### 1. Profile + Contract stage
- Good: a process that fits the product.
- Good: a mock for consumers.
- Bad: one more configuration file.

### 2. Only skip the UI stage
- Good: fewer changes.
- Bad: the API is built without a contract and consumers wait.

## More Information
- Migrated from vault:ADR-0014 (accepted 2026-11-28; summarised in ADR-0001).
- Related: ADR-0016 (policies are selected by this profile); vault:ADR-0020
  (product lifecycle; summarised in ADR-0001).
