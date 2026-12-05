---
status: accepted
date: 2026-11-28
decision-date: 2026-11-28
deciders: Adam Dąbkowski
supersedes:
superseded-by:
---
# ADR-0012 Grilling on two levels before specify

## Context and Problem Statement
The first design had grilling only at the product level; before each feature there
was only `/speckit.clarify` (up to five questions after the spec is written).
Clarify finds gaps in the text but does not walk a decision tree.

## Decision Drivers
- the spec is written from a clarified input
- no duplicated questions
- enforcement that does not rely on unreliable hooks (spec-kit#4200)

## Considered Options
1. Two levels: full grilling of the product or epic (grill-with-docs) + a short
   feature grilling before every `/speckit.specify`; the router does not allow
   specify while decisions are open; clarify only for `NEEDS CLARIFICATION` markers
2. Grilling before specify only

## Decision Outcome
Chosen option: "1".

### Consequences
- Good: answers land in Clarifications, ADRs and the glossary.
- Bad: a feature takes longer to start.

### Confirmation
In the pilot no spec is rewritten because of an unresolved input decision.

## Pros and Cons of the Options

### 1. Two levels
- Good: better specs.
- Good: clarify does not repeat the questions.
- Bad: a longer feature start.

### 2. Before specify only
- Good: simpler.
- Bad: no product spine.

## More Information
- Migrated from vault:ADR-0016 (accepted 2026-11-28; summarised in ADR-0001).
- Requirements: FR-04 (router), FR-05 (grilling before specify).
