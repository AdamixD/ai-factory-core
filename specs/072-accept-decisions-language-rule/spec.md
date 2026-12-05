# Feature Specification: Accept the decisions of #65, #63 and #61; data in another language in constitution VIII

**Feature Branch**: `docs/72-accept-decisions-language-rule`

**Created**: 2026-12-01

**Status**: Draft

**Input**: Issue #72. The maintainer accepted ADR-0033–0037 and FR-21–24, whose features are
merged (#68, #69, #71). Constitution VIII ("everything is in English") contradicts three
accepted language exceptions (ADR-0023, ADR-0036, ADR-0037; review remark R6-5 of spec 063).
Cites FR-19, FR-21–24, NFR-08; ADR-0015, ADR-0019, ADR-0023, ADR-0030, ADR-0033–0037.

## Clarifications

### Session 2026-12-01 (maintainer, decision cards)

- Q: Accept ADR-0033 and FR-22 (router, `factory status`)? → A: Yes, both.
- Q: Accept ADR-0034 and FR-21 (bug triage, defect path)? → A: Yes, both.
- Q: Accept ADR-0035 (TanStack Router behind catalogue adapters)? → A: Yes.
- Q: Accept ADR-0036 and FR-23 (catalogue v1, UX standard)? → A: Yes, both.
- Q: Accept ADR-0037 and FR-24 (UI review and quality gates; supersedes ADR-0015)? → A: Yes,
  both.
- Q: How should constitution VIII stop contradicting the language exceptions? → A: (after the
  maintainer asked for the reasoning) A general rule rather than a list of exceptions: what the
  repository writes is in English; data in another language keeps its language (UI
  translations, verbatim quotes of people, material that stands for a source). Version 1.2.0,
  in the same pull request.
- Q: One pull request or two (the constitution is outside `docs/`, so it needs the full
  path)? → A: One, with a short spec.

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Decisions in force are accepted (Priority: P1)

A developer or an agent reading `docs/adr/` and `docs/requirements/` sees the decisions and
requirements of merged features as accepted, and ADR-0015 as superseded by ADR-0037.

**Independent Test**: `check_doc_ids.py` passes; the index rows and the files agree.

**Acceptance Scenarios**:

1. **Given** the ADR index, **When** it is read, **Then** ADR-0033–0037 are `accepted` with
   decision date 2026-12-01 and ADR-0015 is `superseded` with `superseded-by: ADR-0037`.
2. **Given** the requirements register, **When** it is read, **Then** FR-21–24 are `accepted`.

### User Story 2 - Reviewers stop reporting data in another language (Priority: P1)

A reviewer (the `standards` axis, Spec Kit `analyze`, any agent that reads the constitution)
does not report the Polish UI dictionary, verbatim override reasons or source material as a
breach of principle VIII, in core and in a product.

**Independent Test**: read constitution VIII, the product constitution template, both
`AGENTS.md` and the `standards` checklist: each states the same rule.

**Acceptance Scenarios**:

1. **Given** core's constitution, **When** principle VIII is read, **Then** it says that what the
   repository writes is in English and that data in another language keeps its language, naming
   UI translations, verbatim quotes and source material.
2. **Given** a product made by `factory init`, **When** its constitution and `AGENTS.md` are read,
   **Then** they state the same rule.
3. **Given** the `standards` checklist, **When** item 5 is read, **Then** it lists all three kinds
   of data and cites constitution VIII.

### User Story 3 - CI without cache warnings (Priority: P3)

A maintainer reading a core CI run sees no "No file matched" warning from `setup-uv`.

**Independent Test**: the next CI run has no such annotation.

### Edge Cases

- English prose a developer chooses to write in Polish is not data: the rule keeps it in English.
- A product already initialised keeps its old wording until product sync (F2.3).

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: ADR-0033–0037 MUST be `accepted` with decision date 2026-12-01 and an acceptance
  note; ADR-0015 MUST be `superseded` by ADR-0037; the index MUST match.
- **FR-002**: FR-21–24 MUST be `accepted`.
- **FR-003**: Constitution VIII MUST state the general language rule; the version MUST be 1.2.0
  with a Sync Impact Report.
- **FR-004**: The product constitution template, core's and the products' `AGENTS.md` and the
  `standards` checklist MUST state the same rule; the preset and the bundle MUST be 0.1.1 and
  installed in core without drift.
- **FR-005**: Core CI MUST set `enable-cache: false` on every `astral-sh/setup-uv` step.

## Success Criteria *(mandatory)*

- **SC-001**: Every check in `AGENTS.md`, Init smoke and Template smoke pass.
- **SC-002**: The four texts of FR-003/FR-004 say the same rule (review, axis `standards`).

## Assumptions

- No new ADR: the reasoning is in ADR-0023, ADR-0036 and ADR-0037; the amendment only states
  their common rule (constitution Governance: an ADR when architecturally significant).

## Sources *(mandatory)*

| Source | Version / date | Used for |
|---|---|---|
| Issue #72 | 2026-12-01 | scope |
| Spec 063 `review.md` R6-5 | merged in `26c6ec5` (#69) | the contradiction |
| PRs #68, #69, #71 | merged 2026-12-01 | what was accepted |
| Maintainer decision cards | 2026-12-01 | Clarifications |
