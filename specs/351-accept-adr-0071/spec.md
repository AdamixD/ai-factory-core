# Feature Specification: Accept ADR-0071, CR-010 and FR-43, deprecate FR-30

**Feature Branch**: `chore/351-accept-adr-0071`

**Created**: 2026-12-08

**Status**: Draft

**Input**: Issue #351 (type Task, roadmap T-36). ADR-0071, CR-010 and FR-43 were added as
`proposed` in #349 (issue #345). The maintainer accepted the three on 2026-12-08.

## Clarifications

### Session 2026-12-08 (maintainer)

- Q (card in the coordinator session): Accept ADR-0071, CR-010 and FR-43? → A: "accepted wszystkie
  trzy (Recommended)".
- Q (card in the session of #351): Accept the three, which also deprecates FR-30 and moves its
  citations to FR-43 on the full path? → A: "Yes, accept all three (Recommended)".

## User Scenarios & Testing *(mandatory)*

### User Story 1 - The records name the current review requirement (Priority: P1)

An agent or the maintainer looks up the review requirement or its decision in the register, in a
skill or in a script, or asks the router for pending decisions.

**Why this priority**: a change request is one decision (`af-requirements`); once CR-010 is
accepted, FR-30 is replaced and every current citation names FR-43.

**Independent Test**: `check_doc_ids.py`, `scripts/tests/test_deprecated_citations.py` and
`factory_status.py --json`.

**Acceptance Scenarios**:

1. **Given** the ADRs and the register, **When** they are read, **Then** ADR-0071, CR-010 and
   FR-43 are `accepted` and FR-30 is `deprecated (→ FR-43)`.
2. **Given** the files outside `docs/` and `specs/`, **When** the deprecated-citations test runs,
   **Then** none cites FR-30.
3. **Given** the repository, **When** the router runs, **Then** its pending decisions list none of
   ADR-0071, CR-010 and FR-43.

### Edge Cases

- `docs/` and `specs/` keep FR-30 where they record history; the living descriptions
  (`docs/tech.md`, `docs/structure.md`, `docs/GLOSSARY.md`) cite FR-43.
- FR-43 is not marked `implemented`: that status is set only in the pull request that implements
  an accepted row (`af-requirements` step 6).

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: ADR-0071 MUST be `accepted` with decision date 2026-12-08, in its file and in the
  index; `changes.md` MUST show CR-010 `accepted`; the register MUST show FR-43 `accepted` and
  FR-30 `deprecated (→ FR-43)`.
- **FR-002**: Every citation of FR-30 outside `docs/` and `specs/` MUST name FR-43, and the living
  descriptions in `docs/` MUST cite FR-43. Only the citation text changes.
- **FR-003**: `docs/roadmap.md` MUST have T-36 and MUST show `done` for the items whose pull
  requests merged: T-23 (#349), US-29 (#348), US-30 (#350) and T-35 (#347).

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: `check_doc_ids.py`, `check_roadmap.py`, `test_deprecated_citations.py` and
  `factory_sync --check` pass.

## Assumptions

- No behaviour changes: only statuses, citations and roadmap states.

## Sources *(mandatory)*

| Source | Reference | Used for |
|---|---|---|
| #351 | issue, 2026-12-08 | scope |
| ADR-0071 | `docs/adr/` | the decision accepted |
| CR-010, FR-30, FR-43 | `docs/requirements/` | the rows whose status changes |
| #347, #348, #349, #350 | merged pull requests | roadmap states |
