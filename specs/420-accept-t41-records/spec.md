# Feature Specification: Accept ADR-0076, CR-014, FR-47 and FR-48, deprecate FR-46

**Feature Branch**: `chore/420-accept-t41-records`

**Created**: 2026-12-09

**Status**: Draft

**Input**: Issue #420 (type Task, roadmap T-51). ADR-0076, CR-014, FR-47 and FR-48 were added as
`proposed` in #398 (issue #373, T-41). The maintainer accepted the four on 2026-12-09.

## Clarifications

### Session 2026-12-09 (maintainer)

- Q (cards in the coordinator session): Accept ADR-0076, CR-014, FR-47 and FR-48? → A: "Akceptuję",
  once for each of the four.
- Q (in the session of #373 and #420): Accept the four? → A: "Akceptuję wszystkie cztery".

## User Scenarios & Testing *(mandatory)*

### User Story 1 - The records name the current requirements and decision (Priority: P1)

An agent or the maintainer looks up the consistency guard or the review requirement in the
register, in a skill or in a script, or runs the consistency check or the router.

**Why this priority**: a change request is one decision (`af-requirements`); once CR-014 is
accepted, FR-46 is replaced and every current citation names FR-48. FR-47 and FR-48 are already
implemented on `develop` (spec 373, #398), so the acceptance sets `implemented` directly
(`af-requirements` step 6), and CI `Roadmap` rule 13 would fail an `accepted` FR whose items are
all `done`.

**Independent Test**: `check_doc_ids.py`, `check_roadmap.py`, `test_deprecated_citations.py` and
`check_consistency.py`.

**Acceptance Scenarios**:

1. **Given** the ADRs and the register, **When** they are read, **Then** ADR-0076 and CR-014 are
   `accepted`, FR-47 and FR-48 `implemented`, and FR-46 `deprecated (→ FR-48)`.
2. **Given** the files outside `docs/` and `specs/`, **When** the deprecated-citations test runs,
   **Then** none cites FR-46.
3. **Given** the repository and GitHub, **When** the consistency check runs, **Then** it lists none
   of ADR-0076, CR-014, FR-47 and FR-48.

### Edge Cases

- `docs/adr/`, `docs/requirements/` and `specs/` keep FR-46 where they record history; the living
  descriptions (`AGENTS.md`, `docs/tech.md`, `docs/structure.md`, `docs/GLOSSARY.md`) cite FR-48.
- The roadmap's FR column moves from FR-46 to FR-48 in every row: CI `Roadmap` rejects a deprecated
  requirement there.

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: ADR-0076 MUST be `accepted` with decision date 2026-12-09, in its file and in the
  index; `changes.md` MUST show CR-014 `accepted`; the register MUST show FR-47 and FR-48
  `implemented` and FR-46 `deprecated (→ FR-48)`.
- **FR-002**: Every citation of FR-46 outside `docs/` and `specs/` MUST name FR-48, and the living
  descriptions and the roadmap's FR column MUST cite FR-48. Only the citation text changes.
- **FR-003**: `docs/roadmap.md` MUST have T-51 `done` with issue #420.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: `check_doc_ids.py`, `check_roadmap.py`, `test_deprecated_citations.py` and
  `factory_sync --check` pass, and `check_consistency.py` lists none of the four IDs.

## Assumptions

- No behaviour changes: only statuses, citations and the roadmap.

## Sources *(mandatory)*

| Source | Reference | Used for |
|---|---|---|
| #420 | issue, 2026-12-09 | scope |
| ADR-0076 | `docs/adr/` | the decision accepted |
| CR-014, FR-46, FR-47, FR-48 | `docs/requirements/` | the rows whose status changes |
| #398 | merged pull request, `specs/373-consistency-guard/` | evidence that FR-47 and FR-48 are implemented |
