# Feature Specification: `policies/README.md` – guardrails explained for people and agents

**Feature Branch**: `docs/189-policies-readme`

**Created**: 2026-12-06

**Status**: Draft

**Input**: Issue #189 (type Task, T-03 of core's roadmap, epic E3 #183): ADR-0058, "`policies/README.md`
explains guardrails for people and agents: what a guardrail is, the levels, IDs, scope, lifecycle
and exceptions (a product ADR, ADR-0016). It is not a policy." The file lies outside `docs/`, so the
full path applies (constitution I).

## Clarifications

### Session 2026-12-06 (maintainer)

- Q: How is a policy's `version` bumped? It is not decided anywhere. → A: "SemVer wg wpływu":
  PATCH for wording or an example, MINOR for a new rule or a changed scope or level, MAJOR for a
  removed rule (as T-04 bumped the policies).

## User Scenarios & Testing *(mandatory)*

### User Story 1 - A maintainer adds or changes a guardrail (Priority: P1)

**Why this priority**: the rules of the format, the levels, scope and coverage are spread over
ADR-0016, ADR-0017, ADR-0047, ADR-0058 and `docs/tech.md`.

**Independent Test**: reading `policies/README.md` alone answers: what goes into `policies/`, how a
rule is written, which level to choose, how its scope is written, what check a `MUST` needs and
which steps a change takes.

**Acceptance Scenarios**:

1. **Given** a new rule, **When** the maintainer follows the README, **Then** it has an ID with the
   domain's prefix, a level, an optional scope note, one sentence, an example pair and a rationale,
   and for a `MUST` a check named with the ID in each layer where it applies.
2. **Given** a rule that cannot be checked deterministically, **When** the README is read, **Then**
   it says the rule is a `SHOULD`.

### User Story 2 - An agent or reviewer reads what "advisory" means (Priority: P1)

**Acceptance Scenarios**:

1. **Given** a review finding on a violated `MUST`, **When** the README is read, **Then** it says the
   finding cites the ID, is P0 and blocks until fixed or overridden, and that review is never the
   guarantee of a `MUST` (ADR-0058).

### User Story 3 - A product team needs an exception (Priority: P2)

**Acceptance Scenarios**:

1. **Given** a product that cannot follow a rule, **When** the README is read, **Then** it says the
   exception is a product ADR naming the rule ID, and that managed rules and checks are not edited
   in the product (ADR-0016).

### Edge Cases

- A new domain (for example one added by a stack package's item): the README describes domains in
  general and needs no change.
- Planned parts (per-rule filtering US-08, the policies index US-09, the Copilot target E6) are
  named as planned, with their item.

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: `policies/README.md` MUST explain what a guardrail and a policy are, and where
  know-how lives instead (ADR-0016).
- **FR-002**: it MUST describe the rule format, the two levels and the meaning of "advisory" review
  (ADR-0058), the IDs, the scope selectors and file classes, where a rule reaches, the checks and
  the coverage script (ADR-0058), the lifecycle and exceptions (ADR-0016).
- **FR-003**: it MUST state that it is not a policy; the generator MUST keep ignoring it (it reads
  only `policies/<domain>/POLICY.md`).
- **FR-004**: `docs/structure.md` MUST list the file; the roadmap row of T-03 MUST be done.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: `factory sync --check` passes with the README in `policies/`; the scenarios above are
  answered by the README without other files.

## Sources *(mandatory)*

| Source | Reference | Used for |
|---|---|---|
| ADR-0058, ADR-0016, ADR-0017, ADR-0047, ADR-0041 | `docs/adr/` | content of every section |
| Constitution I, VI, VII | `.specify/memory/constitution.md` | full path, checks, decisions |
| #189, #167 | issues | the task; the coverage script it describes |
| Maintainer | session 2026-12-06: "SemVer wg wpływu" | the version rule of the lifecycle |
| Coordinator, 2026-12-06 | session message: describe domains in general, not as a closed list (US-04 adds `policies/api/` and `policies/auth/`) | the domains paragraph |
