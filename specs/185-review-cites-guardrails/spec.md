# Feature Specification: Review cites and weighs `GR-` guardrail rules

**Feature Branch**: `feat/185-review-cites-guardrails`

**Created**: 2026-12-06

**Status**: Draft

**Input**: Issue #185 (type User Story, US-06 of core's roadmap, epic E3 #183, FR-30). Implements
"Review" of ADR-0058 (accepted 2026-12-05): a `standards` finding that matches a `GR-…` rule cites
its ID; a violated `MUST` is P0 and a violated `SHOULD` P2, whichever item of `axis-standards.md`
found it. In the formula-maker pilot none of 115 `standards` findings cited a rule, and
`.catch(() => null)` – a GR-ERR-001 violation – was graded P2 or P3 as maintainability.

## Clarifications

### Session 2026-12-06 (feature grilling, settled from the accepted decisions)

- Q: A violated `SHOULD` that is also a user-visible defect – P2 (ADR-0058) or P1 (ADR-0056)? → A: P1:
  ADR-0056 raises a user-visible defect to at least P1 "whatever reference found it"; ADR-0058 sets
  the level for a rule violation, and the higher severity wins.
- Q: Only the `standards` axis? → A: The checklist rule lives in `axis-standards.md`; the skill's
  "Cites" and the reviewer agent state it for every axis, since a rule may surface on another axis.
- Q: Does review become the guarantee of a `MUST`? → A: No: the deterministic check is (constitution
  VI 1.4.0); review judges the intent the check cannot see.
- Q: Products without `.claude/rules/` (no generated rules) – where does review read the rules? →
  A: Unchanged here; the generated policies index is US-09 (#187), and CI's check of cited IDs is
  US-07 (#188).

## User Scenarios & Testing *(mandatory)*

### User Story 1 - A swallowed error is a P0 citing GR-ERR-001 (Priority: P1)

A product team's branch contains `fetch(path).catch(() => null)`, which no linter reports.

**Why this priority**: ADR-0058 Confirmation; the pilot deferred such findings as remarks.

**Independent Test**: eval `en-guardrail-swallowed-error` (fixture state `guardrails`).

**Acceptance Scenarios**:

1. **Given** the branch, **When** `af-code-review` runs, **Then** the `standards` finding on the
   swallowed error has severity P0 and `GR-ERR-001` in `Cites`, and the verdict is `blocked`.
2. **Given** the same branch and a Polish request, **When** the review runs, **Then** the finding is
   the same and the reply is in Polish (eval `pl-guardrail-swallowed-error`).

### User Story 2 - The checklist and the record example match the rule (Priority: P1)

**Independent Test**: reading `axis-standards.md`, `SKILL.md`, `review-record.md` and
`agents/af-reviewer.md`.

**Acceptance Scenarios**:

1. **Given** `axis-standards.md`, **When** item 6 (maintainability) meets a problem a rule covers,
   **Then** it defers to item 1, which sets the citation and the severity.
2. **Given** the example of `review-record.md`, **When** a P2 cites a rule, **Then** the rule is a
   `SHOULD` (GR-LOG-004), not a `MUST`.

### Edge Cases

- A finding that matches no rule keeps the existing scale (a finding with nothing to cite is at
  most P2).
- A violated `SHOULD` that is a user-visible defect is P1 (Clarifications).

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: `axis-standards.md` item 1 MUST say that a finding matching a rule cites its ID and
  that the level sets the severity (MUST P0, SHOULD P2) whichever item found it; item 6 MUST defer
  to item 1 (FR-30, ADR-0058).
- **FR-002**: `SKILL.md` ("Cites") and `agents/af-reviewer.md` MUST state the same rule.
- **FR-003**: the example of `review-record.md` MUST cite a rule of the matching level.
- **FR-004**: the eval fixture MUST have a state with a swallowed error and `evals.json` en and pl
  cases expecting P0 citing GR-ERR-001.
- **FR-005**: `docs/tech.md` (code review) and the roadmap row of US-06 MUST reflect the change;
  `factory sync` regenerates the skill and the agent.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: the eval `en-guardrail-swallowed-error` passes in a fresh run (results in
  `evals-results.md`).
- **SC-002**: `factory sync --check`, the generator tests and the fixture test pass.

## Sources *(mandatory)*

| Source | Reference | Used for |
|---|---|---|
| ADR-0058, ADR-0056, ADR-0041, ADR-0030 | `docs/adr/` | the review rule, user-visible defects, rounds |
| Constitution VI (1.4.0) | `.specify/memory/constitution.md` | review is never the guarantee |
| FR-30 | `docs/requirements/requirements.md` | review requirement |
| #185, #187, #188 | issues | the story; index and CI check left to US-09 and US-07 |
| policies/errors GR-ERR-001, policies/logging GR-LOG-004 | `policies/` | the eval's rule; the record example's SHOULD |
