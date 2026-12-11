# Feature Specification: Accept CR-024 and FR-63, deprecate FR-58

**Feature Branch**: `chore/591-accept-cr024-fr63`

**Created**: 2026-12-11

**Status**: Draft

**Input**: Issue #591 (type Task). CR-024 and FR-63 (US-44, #464) were recorded `proposed`; FR-63
replaces FR-58 and writes no `.github/instructions/af-*` beside a Claude target (ADR-0103). The
maintainer accepted them on 2026-12-11. The other acceptances of that answer (ADR-0106, ADR-0107,
CR-025, FR-64) were recorded in #589 on the lean path; this one moves citations outside `docs/`, so
it takes the full path, as spec 538 did.

## Clarifications

### Session 2026-12-11 (maintainer, coordinator session)

- Q: Accept CR-024 and FR-63 (with ADR-0106, CR-025, ADR-0107 and FR-64)? → A: "Akceptuję
  wszystkie".
- Q: Is FR-63 `implemented` once accepted? → A: No, `accepted`: its last clause, every process step
  completable in the VS Code Copilot harness, waits for the pilot T-69 (#469; ADR-0076).

## User Scenarios & Testing *(mandatory)*

### User Story 1 - The records name the current Copilot parity requirement (Priority: P1)

An agent or the maintainer looks up Copilot parity in the register, the roadmap, a workflow step or
the generator, or runs the roadmap and deprecated-citation checks.

**Why this priority**: a change request is one decision (`af-requirements`); once CR-024 is
accepted, FR-58 is replaced and every current citation names FR-63. FR-63 stays `accepted`: its
pilot T-69 has not run.

**Independent Test**: `check_doc_ids.py`, `check_roadmap.py`, `test_deprecated_citations.py` and
`factory_sync --check`.

**Acceptance Scenarios**:

1. **Given** the registers, **When** they are read, **Then** CR-024 is `accepted`, FR-63
   `accepted` with the maintainer's acceptance of 2026-12-11 in its Source, and FR-58
   `deprecated (→ FR-63)`.
2. **Given** the files outside `docs/` and `specs/`, **When** the deprecated-citations test runs,
   **Then** none cites FR-58.
3. **Given** the roadmap, **When** CI `Roadmap` runs, **Then** no row's FR column cites FR-58.

### Edge Cases

- `specs/`, the ADRs, the registers and the roadmap's columns other than FR keep FR-58 where they
  record history; the test allows them. The living descriptions of `docs/` (`docs/tech.md`,
  `docs/product.md`, a runbook) cite FR-63 (constitution II).
- A roadmap row that cites both FR-58 and FR-63 (US-44) keeps FR-63 once.
- Rows of other open branches (T-66 #466 changes the T-66 row; T-88 #597 the registers) may touch
  the same tables: only the citation and status cells change, so the register merge driver merges
  them by ID.

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: `changes.md` MUST show CR-024 `accepted`, its Source naming the maintainer's
  acceptance of 2026-12-11; the register MUST show FR-63 `accepted` (Source: "accepted by the
  maintainer 2026-12-11") and FR-58 `deprecated (→ FR-63)`.
- **FR-002**: Every citation of FR-58 outside `docs/` and `specs/` MUST name FR-63, and the
  roadmap's FR column MUST cite FR-63 where it cited FR-58. Only the citation text changes.
- **FR-003**: The living descriptions of `docs/` that cite FR-58 for current behaviour
  (`docs/tech.md`, `docs/product.md`, `docs/runbooks/copilot-harness-test.md`) MUST cite FR-63.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: `check_doc_ids.py`, `check_roadmap.py`, `test_deprecated_citations.py` and
  `factory_sync --check` pass, and no file outside `docs/` and `specs/` cites FR-58; in `docs/`,
  only the ADRs, the registers and the roadmap's non-FR columns still do.

## Assumptions

- No behaviour changes: only statuses, citations and the roadmap's FR column.
- ADR-0103, the decision behind FR-63, is already `accepted` (2026-12-10).

## Sources *(mandatory)*

**Jira**: –

| Source | Reference | Used for |
|---|---|---|
| #591 | issue, 2026-12-11 | scope |
| CR-024, FR-58, FR-63 | `docs/requirements/` | the rows whose status changes |
| ADR-0103 | `docs/adr/`, accepted 2026-12-10 | the decision FR-63 records |
| ADR-0076 | `docs/adr/` | FR-63 stays `accepted` until its pilot T-69 (#469) |
| spec 538 | `specs/538-accept-adr-cr022/` | the precedent for an acceptance with citations outside `docs/` |
