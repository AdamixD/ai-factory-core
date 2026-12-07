# Feature Specification: Deferred review findings due before v0.2.0

**Feature Branch**: `chore/268-deferred-gate`

**Created**: 2026-12-07

**Status**: Draft

**Input**: Issue #268 (type Task) and the other open "Deferred review findings of …" issues
#257, #259, #273, #275 and #282. The gate `deferred-findings` (ADR-0054, ADR-0059) blocks core's
stage move to v0.2.0 until each finding is fixed or moved. This change fixes the findings that
fall due now; the UI findings of #259 (R4-1 to R4-3) move to US-19 #237 and those of #273 (R2-1,
R2-2) to US-10 #197 (coordinator, by issue comment).

## User Scenarios & Testing *(mandatory)*

### User Story 1 - A sync pull request fails closed (Priority: P1)

A product receives a sync pull request from core (ADR-0064).

**Independent Test**: `scripts/tests/test_sync_exemption.py`, `scripts/tests/test_core_sync_job.py`,
`generator/tests/test_product_sync.py`.

**Acceptance Scenarios**:

1. **Given** a lock or Spec Kit pin at the head or the merge base that cannot be parsed, **When**
   `sync_exemption.py` decides, **Then** the pull request is not exempt (#268 R4-2).
2. **Given** a merge-base lock that is not valid JSON, **When** `Core sync` reads the lock of a
   pull request without one, **Then** the job fails (#268 R4-5).
3. **Given** a Spec Kit directory of the product that is a symbolic link, **When** product sync
   writes, **Then** it refuses before writing anything; `--check` follows no linked `.specify` or
   `.claude/skills/speckit-*` (#268 R4-6, R5-2).

### User Story 2 - Documents match the code (Priority: P2)

**Acceptance Scenarios**:

1. `stacks/README.md` and `docs/tech.md` name the `stack.yaml` refusals (#268 R4-3).
2. `docs/tech.md` names the `develop-pr` command, its arguments, exit codes, the open pull
   request case and the import side effects, and the first-sync line as the code writes it
   (#275 R3-1, R3-2; #268 R4-7). The spec directories 199 and 203 stay unchanged (NFR-10).
3. `docs/roadmap.md` T-23 drops R8-1, closed by #227 (#282 R2-1).

### Edge Cases

- A lock or pin missing at the merge base keeps the old behaviour (no downgrade check, no
  drift exclusions); only an existing but unreadable one refuses.
- Spec Kit installs some skill files as links; those links still compare by target.

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: `sync_exemption.py` MUST refuse the exemption when an existing lock or pin cannot
  be parsed (#268 R4-2).
- **FR-002**: `Core sync` MUST fail when the merge-base lock exists but is not valid (#268 R4-5).
- **FR-003**: Product sync MUST refuse when a Spec Kit directory under the product is a symbolic
  link, and `owned()` MUST NOT follow a linked base (#268 R4-6, R5-2).
- **FR-004**: Tests MUST cover the link branches of `same()` and `owned()` (#268 R5-1).
- **FR-005**: `check_must_coverage.py` MUST read `Rule.scope` instead of parsing the scope note
  again (#257 R3-1); `generator/tests/test_sync.py` follows PEP 8 blank lines (#257 R3-2).
- **FR-006**: The documents MUST match the code (#268 R4-3, R4-7; #275 R3-1, R3-2; #282 R2-1).

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: the script and generator tests, `check_roadmap.py`, `check_doc_ids.py`,
  `check_must_coverage.py`, `factory_sync --check` and `check_spec_artifacts.py` pass.

## Sources *(mandatory)*

| Source | Reference | Used for |
|---|---|---|
| #257 | Deferred review findings of #186 | R3-1, R3-2 |
| #259 | Deferred review findings of the dashboard graph | R4-1 to R4-3, moved to US-19 #237 |
| #268 | Deferred review findings of #199 | R4-2 to R4-8, R5-1, R5-2 |
| #273 | Deferred review findings of the catalogue data table | R2-1, R2-2, moved to US-10 #197 |
| #275 | Deferred review findings of #203 | R3-1, R3-2 |
| #282 | Deferred review findings of #227 | R2-1 |
