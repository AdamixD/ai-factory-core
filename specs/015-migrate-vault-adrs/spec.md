# Feature Specification: Migrate accepted design-vault ADRs to `docs/adr/`

**Feature Branch**: `chore/15-migrate-vault-adrs`

**Created**: 2026-11-29

**Status**: Draft

**Input**: User description: "Issue #15, roadmap F1.7. Migrate the accepted
design-vault ADRs scoped to core or to all repositories into `docs/adr/` in
English, in this repository's ADR form. Numbering per ADR-0001: the next free
number, with `vault:ADR-NNNN` in 'More Information'. Status `accepted` with the
vault decision date. vault:ADR-0021 is already ADR-0002 (link, do not duplicate).
Out of scope: product-scoped vault:ADR-0015 and
vault:ADR-0020. Priority: vault:ADR-0022 must be in core before F1.5."

## Clarifications

### Session 2026-11-29
- Q: One pull request or vault:ADR-0022 first? → A: one pull request, adapted to
  the repository's ADR form.
- Q: Status of migrated ADRs? → A: `accepted`, `decision-date` from the vault; the
  maintainer's approval of the pull request confirms the translation.
- Q: vault:ADR-0023 was accepted during this work – include it? → A: yes, as
  ADR-0017 (it refines ADR-0016).
- Q: How does a repository ADR show that it comes from the vault? → A: the Context
  is self-contained (no vault notes or links); provenance is one line in
  "More Information" (`Migrated from vault:ADR-NNNN …`), and
  `docs/adr/README.md` has a vault → repository table.

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Decisions are readable in the repository (Priority: P1)

A developer or agent working in core reads a decision (rationale, options,
consequences) in English in `docs/adr/` without opening the Polish vault.

**Independent Test**: every vault ID in scope maps to exactly one repository ADR
in the README table; `python3 scripts/ci/check_doc_ids.py` passes.

**Acceptance Scenarios**:

1. **Given** vault:ADR-0022, **When** a developer opens `docs/adr/`, **Then**
   ADR-0016 holds the full decision in English with status `accepted`.
2. **Given** vault:ADR-0021, **When** the mapping is read, **Then** it points to the
   existing ADR-0002 and no new file duplicates it.

## Requirements *(mandatory)*

- **FR-A**: Thirteen ADRs (ADR-0005 to ADR-0017) for vault IDs 0002, 0005, 0006,
  0008, 0012, 0013, 0014, 0016, 0017, 0018, 0019, 0022, 0023, numbered in vault order.
- **FR-B**: Each names its vault ID in "More Information"; cross-references use
  repository numbers; vault-only notes are not linked.
- **FR-C**: Later repository decisions that refine a migrated one are named in its
  "More Information" (no rewriting of ADR-0001 to ADR-0004).
- **FR-D**: `docs/` references to vault ADRs that now have repository numbers are
  updated (runbook, requirements register, roadmap).

## Success Criteria *(mandatory)*

- **SC-001**: All checks in `AGENTS.md` pass.
- **SC-002**: No ADR file in this change links to a vault note.
