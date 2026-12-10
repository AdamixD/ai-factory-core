# Feature Specification: Accept ADR-0097 to ADR-0099, ADR-0101 and CR-022, deprecate FR-04 and FR-22

**Feature Branch**: `chore/538-accept-adr-cr022`

**Created**: 2026-12-10

**Status**: Draft

**Input**: Issue #538 (type Task). ADR-0097 (US-19, #521), ADR-0098 (T-71, #518), ADR-0099 and
ADR-0101 and CR-022 with FR-59, FR-60 and FR-61 (T-75, #516) were recorded `proposed`. The
maintainer accepted them on 2026-12-10.

## Clarifications

### Session 2026-12-10 (maintainer, coordinator session)

- Q: Accept ADR-0097, ADR-0098, ADR-0099, ADR-0101 and CR-022 with FR-59…61? → A: "Akceptuję
  wszystkie".

## User Scenarios & Testing *(mandatory)*

### User Story 1 - The records name the current requirements and decisions (Priority: P1)

An agent or the maintainer looks up the router's interaction rule or the state document in the
register, in a skill or in a script, or runs the consistency check or the router.

**Why this priority**: a change request is one decision (`af-requirements`); once CR-022 is
accepted, FR-04 and FR-22 are replaced and every current citation names FR-59 or FR-60. FR-59,
FR-60 and FR-61 stay `accepted`: their items US-46, US-48 and US-49 are not merged yet.

**Independent Test**: `check_doc_ids.py`, `check_roadmap.py`, `test_deprecated_citations.py` and
`factory_sync --check`.

**Acceptance Scenarios**:

1. **Given** the ADRs and the registers, **When** they are read, **Then** ADR-0097, ADR-0098,
   ADR-0099, ADR-0101 and CR-022 are `accepted`, FR-59, FR-60 and FR-61 `accepted`, FR-04
   `deprecated (→ FR-59)` and FR-22 `deprecated (→ FR-60)`.
2. **Given** the files outside `docs/` and `specs/`, **When** the deprecated-citations test runs,
   **Then** none cites FR-04 or FR-22.

### Edge Cases

- `docs/adr/`, `docs/requirements/` and `specs/` keep FR-04 and FR-22 where they record history.
- The roadmap's FR column moves to the replacement (E1): CI `Roadmap` rejects a deprecated
  requirement there.
- A test fixture's own FR-04 (`scripts/tests/test_check_roadmap.py`) is sample data and stays; only
  its comments stop citing it.

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: ADR-0097, ADR-0098, ADR-0099 and ADR-0101 MUST be `accepted` with decision date
  2026-12-10, in their files and in the index; `changes.md` MUST show CR-022 `accepted`; the
  register MUST show FR-59, FR-60 and FR-61 `accepted`, FR-04 `deprecated (→ FR-59)` and FR-22
  `deprecated (→ FR-60)`.
- **FR-002**: Every citation of FR-04 or FR-22 outside `docs/` and `specs/` MUST name FR-59 or
  FR-60, and the roadmap's FR column MUST cite the replacement. Only the citation text changes.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: `check_doc_ids.py`, `check_roadmap.py`, `test_deprecated_citations.py` and
  `factory_sync --check` pass.

## Assumptions

- No behaviour changes: only statuses, citations and the roadmap's FR column.

## Sources *(mandatory)*

| Source | Reference | Used for |
|---|---|---|
| #538 | issue, 2026-12-10 | scope |
| ADR-0097, ADR-0098, ADR-0099, ADR-0101 | `docs/adr/` | the decisions accepted |
| CR-022, FR-04, FR-22, FR-59, FR-60, FR-61 | `docs/requirements/` | the rows whose status changes |

**Jira**: –
