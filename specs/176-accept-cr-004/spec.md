# Feature Specification: Accept CR-004 and FR-30, deprecate FR-25

**Feature Branch**: `chore/176-accept-cr-004`

**Created**: 2026-12-05

**Status**: Draft

**Input**: Issue #176 (type Task). The maintainer accepted CR-004 and FR-30 on 2026-12-05 in
session ("Akceptuję CR-004 i FR-30"). CR-004 and FR-30 were added as `proposed` in #175
(issue #170, ADR-0056).

## Clarifications

### Session 2026-12-05 (maintainer)

- Q: Accept CR-004, and with it the wording of FR-30? → A: "Akceptuję CR-004 i FR-30".

## User Scenarios & Testing *(mandatory)*

### User Story 1 - The register names the current review requirement (Priority: P1)

An agent or the maintainer looks up the review requirement in the register, in a skill or in
a script.

**Why this priority**: a change request is one decision (af-requirements); once it is
accepted, FR-25 is replaced and every current citation names FR-30.

**Independent Test**: `check_doc_ids.py` and `scripts/tests/test_deprecated_citations.py`.

**Acceptance Scenarios**:

1. **Given** the register, **When** it is read, **Then** CR-004 is `accepted`, FR-25 is
   `deprecated (→ FR-30)` and FR-30 is `accepted`.
2. **Given** the files outside `docs/` and `specs/`, **When** the deprecated-citations test
   runs, **Then** none cites FR-25.

### Edge Cases

- `docs/` and `specs/` may keep FR-25 where they record history (spec 102); the living
  descriptions (`docs/tech.md`, `docs/structure.md`, `docs/GLOSSARY.md`) cite FR-30.
- FR-30 is not `implemented` yet: that status is set only in the pull request that implements
  an accepted row (af-requirements step 6).

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: `docs/requirements/changes.md` MUST show CR-004 `accepted`;
  `docs/requirements/requirements.md` MUST show FR-25 `deprecated (→ FR-30)` and FR-30
  `accepted`.
- **FR-002**: Every citation of FR-25 outside `docs/` and `specs/` MUST name FR-30, and the
  living descriptions in `docs/` MUST cite FR-30.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: `check_doc_ids.py`, `test_deprecated_citations.py` and `factory_sync --check`
  pass.

## Assumptions

- No behaviour changes: only statuses and citations.

## Sources *(mandatory)*

| Source | Reference | Used for |
|---|---|---|
| #176 | issue, 2026-12-05 | scope |
| CR-004, FR-25, FR-30 | `docs/requirements/` | the rows whose status changes |
| ADR-0056 | `docs/adr/` | the decision CR-004 records |
