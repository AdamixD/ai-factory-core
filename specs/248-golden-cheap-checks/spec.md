# Feature Specification: Golden mutations leave the cheap checks green

**Feature Branch**: `fix/248-golden-cheap-checks`

**Created**: 2026-12-06

**Status**: Draft

**Input**: Issue #248 (deferred review findings; core ADR-0054, ADR-0059).

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Golden mutations leave the cheap checks green (Priority: P2)

**Why this priority**: Finding R4-1 of #195 (plan decision 8 of spec 195): a mutation that also breaks an unrelated gate went unnoticed.

**Independent Test**: `golden.py run` on a fresh fastapi product: 7 steps ok, 12 mutations caught, exit 0 (DB_PORT=55432).

**Acceptance Scenarios**:

1. **Given** the finding of issue #248, **When** the change is applied, **Then** after each mutation `golden.py run` reruns ruff and lint-imports and expects them green, except ruff for the `sqlmodel` and `HTTPBasic` mutations.

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: after each mutation `golden.py run` reruns ruff and lint-imports and expects them green, except ruff for the `sqlmodel` and `HTTPBasic` mutations.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: `golden.py run` on a fresh fastapi product: 7 steps ok, 12 mutations caught, exit 0 (DB_PORT=55432).

## Sources *(mandatory)*

| Source | Reference | Used for |
|---|---|---|
| Issue #248 | review of #195 (PR #244), R4-1, `stacks/fastapi/golden/golden.py` | the finding and the fix |
