# Feature Specification: Accept CR-005 and FR-31, deprecate FR-26

**Feature Branch**: `chore/208-accept-cr-005`

**Created**: 2026-12-05

**Status**: Draft

**Input**: Issue #208 (type Task, T-14 of core's roadmap). The maintainer accepted CR-005 on
2026-12-05 in session ("Akceptuję CR-005"), answering the question whether CR-005 and the
wording of FR-31 are accepted with FR-26 deprecated. CR-005 and FR-31 were added as `proposed`
in #191 (issue #184, ADR-0044).

## Clarifications

### Session 2026-12-05 (maintainer)

- Q: Accept CR-005 and the wording of FR-31 (FR-26 → deprecated)? → A: "Akceptuję CR-005".

## User Scenarios & Testing *(mandatory)*

### User Story 1 - The register names the current roadmap requirement (Priority: P1)

An agent or the maintainer looks up the roadmap requirement in the register, the roadmap, a
skill or a script.

**Why this priority**: a change request is one decision (af-requirements); once it is
accepted, FR-26 is replaced and every current citation names FR-31.

**Independent Test**: `check_doc_ids.py`, `check_roadmap.py` and
`scripts/tests/test_deprecated_citations.py`.

**Acceptance Scenarios**:

1. **Given** the register, **When** it is read, **Then** CR-005 is `accepted`, FR-26 is
   `deprecated (→ FR-31)` and FR-31 is `accepted`.
2. **Given** the files outside `docs/` and `specs/`, **When** the deprecated-citations test
   runs, **Then** none cites FR-26.
3. **Given** core's roadmap, **When** CI `Roadmap` runs, **Then** no item cites the deprecated
   FR-26 and every requirement not deprecated is covered.

### Edge Cases

- `docs/` and `specs/` may keep FR-26 where they record history (spec 102); the living
  descriptions (`docs/roadmap.md`, `docs/tech.md`) cite FR-31.
- FR-31 is not `implemented` here: that status is set only in the pull request that
  implements an accepted row (af-requirements step 6).

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: `docs/requirements/changes.md` MUST show CR-005 `accepted`;
  `docs/requirements/requirements.md` MUST show FR-26 `deprecated (→ FR-31)` and FR-31
  `accepted`.
- **FR-002**: Every citation of FR-26 outside `docs/` and `specs/` MUST name FR-31, and the
  living descriptions in `docs/` MUST cite FR-31; the roadmap's E1 cites FR-31 instead of
  FR-26.
- **FR-003**: The roadmap records this work as T-14 (#208) under E2 and T-13 (#206) as done.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: `check_doc_ids.py`, `check_roadmap.py`, `test_deprecated_citations.py`,
  `factory_sync --check` and the script tests pass.

## Sources *(mandatory)*

| Source | Reference | Used for |
|---|---|---|
| Maintainer | session 2026-12-05, "Akceptuję CR-005" | the acceptance |
| CR-005, FR-26, FR-31 | `docs/requirements/` | the rows changed |
| #191, #184, ADR-0044 | pull request, issue, ADR | where CR-005 and FR-31 were added |
