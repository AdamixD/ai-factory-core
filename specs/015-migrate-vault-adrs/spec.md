# Feature Specification: Migrate accepted design-vault ADRs to `docs/adr/`

**Feature Branch**: `chore/15-migrate-vault-adrs`

**Created**: 2026-11-29

**Status**: Draft

**Input**: User description: "Issue #15, roadmap F1.7. Migrate the accepted
design-vault ADRs scoped to core or to all repositories into `docs/adr/` in
English, in this repository's ADR form. Numbering per ADR-0001: the next free
number, with `vault:ADR-NNNN` in 'More Information'. vault:ADR-0021 is already
ADR-0002 (link, do not duplicate). Out of scope: product-scoped vault:ADR-0015 and
vault:ADR-0020. Priority: vault:ADR-0022 must be in core before F1.5."

## Clarifications

### Session 2026-11-29
- Q: One pull request, or vault:ADR-0022 first and the rest later? → A: one pull
  request, with the ADRs adapted to the repository's ADR form (not a literal
  translation).
- Q: Status of a migrated ADR? → A: `accepted`, with `decision-date` from the
  vault; the maintainer's approval of the pull request confirms the translation.
- Q: vault:ADR-0023 was accepted during this work – include it? → A: yes, as the
  next number (it refines vault:ADR-0022).
- Q: How does a repository ADR show that it comes from the vault? → A: the Context
  is self-contained (no vault notes or links); provenance is one line in
  "More Information" (`Migrated from vault:ADR-NNNN …`), and the ADR index has a
  vault → repository table.

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Read a decision in the repository (Priority: P1)

A developer or agent working in core reads a binding decision – context, options,
outcome, consequences – in English in `docs/adr/`, without opening the Polish
design vault.

**Why this priority**: the repository is the source of truth for core decisions;
until now most of them exist here only as one-line summaries in ADR-0001, and
vault:ADR-0022 (needed by F1.5) and vault:ADR-0023 are not here at all.

**Independent Test**: open any migrated ADR and find the full decision record; it
contains no link to a vault note.

**Acceptance Scenarios**:

1. **Given** vault:ADR-0022, **When** a developer opens `docs/adr/`, **Then** one
   repository ADR holds the full decision in English with status `accepted`.
2. **Given** any migrated ADR, **When** it is read, **Then** its Context explains
   the problem without referring to vault notes, and "More Information" names the
   vault ID it came from.

---

### User Story 2 - Find the repository ADR for a vault ID (Priority: P1)

A developer who sees `vault:ADR-NNNN` (in ADR-0001, ADR-0002, a spec or the vault
roadmap) finds the matching repository ADR in one step.

**Why this priority**: existing documents cite vault IDs; numbers differ between
vault and repository.

**Independent Test**: the ADR index maps every vault ID in scope to exactly one
repository ADR.

**Acceptance Scenarios**:

1. **Given** vault:ADR-0021, **When** the mapping is read, **Then** it points to
   the existing ADR-0002, and no new file duplicates it.
2. **Given** a product-scoped vault ID (0015, 0020), **When** the index is read,
   **Then** it says the decision stays summarised in ADR-0001.

---

### User Story 3 - Living docs cite repository numbers (Priority: P2)

A reader of `docs/` (runbooks, requirements register, roadmap) is pointed to a
repository ADR, not to a vault ID, wherever a repository ADR now exists.

**Why this priority**: constitution II – `docs/` is the living state, updated in
the same pull request.

**Independent Test**: outside `docs/adr/` and `specs/`, no `vault:ADR-` reference
remains for a migrated ID.

**Acceptance Scenarios**:

1. **Given** the self-install runbook, **When** it is read, **Then** it cites the
   repository ADR for "core installs from HEAD".

---

### Edge Cases

- A migrated decision was later refined by a repository ADR (vault:ADR-0005 by
  ADR-0002 and ADR-0004; vault:ADR-0013 by vault:ADR-0022): the migrated ADR names
  the refining ADR in "More Information"; existing ADRs are not rewritten.
- A migrated ADR relies on a superseded vault ADR (vault:ADR-0019 keeps "the rest
  of the set" from vault:ADR-0009): the still-valid content is stated in the
  migrated ADR itself.
- A vault ADR cites bare issue numbers of external projects: each is attributed to
  its project from the context, and the attribution is listed for review.
- Another pull request adds an ADR at the same time: numbers are rechecked on the
  current `develop` before merging (AGENTS.md, ADR-0003).

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: The change MUST add one repository ADR per accepted vault ADR with
  scope `core` or `all` (vault IDs 0002, 0005, 0006, 0008, 0012, 0013, 0014, 0016,
  0017, 0018, 0019, 0022, 0023), numbered from the next free number in vault order.
- **FR-002**: Each migrated ADR MUST have status `accepted`, `decision-date` from the
  vault and the repository frontmatter fields.
- **FR-003**: Each migrated ADR MUST name its vault ID in "More Information"; its
  cross-references MUST use repository numbers where they exist; it MUST NOT link
  to vault notes.
- **FR-004**: Later decisions that refine a migrated one MUST be named in its "More
  Information"; ADR-0001 to ADR-0004 MUST NOT be edited.
- **FR-005**: The ADR index MUST list every new ADR (rows appended at the end) and a
  vault → repository table that includes vault:ADR-0021 → ADR-0002.
- **FR-006**: References to migrated vault IDs in `docs/` outside `docs/adr/` MUST
  be replaced by repository numbers.

### Key Entities

- **Vault ADR**: decision in the design vault (Polish), with `status`, `zakres`
  (scope) and `data-decyzji` (decision date).
- **Repository ADR**: MADR 4.0 file in `docs/adr/`, numbered independently.
- **Mapping**: vault ID → repository ADR number, in the ADR index.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: 13 of 13 in-scope vault ADRs have exactly one repository ADR; 0
  duplicates of vault:ADR-0021.
- **SC-002**: 0 links to vault notes in the new ADR files.
- **SC-003**: All checks listed in `AGENTS.md` pass.
- **SC-004**: The maintainer approves the translation in review without a change
  to any decision's substance.

## Assumptions

- The vault ADR files are the authoritative content; research notes behind them
  stay in the vault and are described, not linked.
- `zakres: wszystkie` (all) counts as in scope; `zakres: product` and
  `zakres: vault` do not.
- Proposed, superseded and rejected vault ADRs are not migrated.
