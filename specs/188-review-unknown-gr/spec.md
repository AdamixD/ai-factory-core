# Feature Specification: CI `Review record` rejects unknown `GR-` IDs in Cites

**Feature Branch**: `feat/188-review-unknown-gr`

**Created**: 2026-12-06

**Status**: Draft

**Input**: Issue #188 (type User Story, US-07 of core's roadmap, epic E3 #183, FR-30). Implements
the decision "Cited IDs" of ADR-0058: CI `Review record` (`scripts/ci/check_review_record.py`)
rejects a `Cites` value of the form `GR-<DOM>-NNN` that no policy defines – in core from
`policies/`, in products from `.factory/policies.md` (US-09, #187).

## Clarifications

### Session 2026-12-06 (maintainer, feature grilling of #188)

- Q: Where does the check read the known rule IDs? → A: From the head of the pull request
  branch, as it reads `review.md`: a pull request that adds a rule may cite it.
- Q: Which `Cites` cells are checked? → A: Every round of `review.md`, and on the lean path the
  findings table of the description when it has one, whatever the verdict.
- Q: A product cites a `GR-` ID but has no `.factory/policies.md` (created before product
  sync)? → A: The check fails and says to run `factory sync`: the script and the index arrive
  together with sync, so a missing index is a broken state.
- Q: Does FR-30's text change? → A: No. The rule is part of FR-30's checked record and is traced
  by ADR-0058; no CR.

Settled by ADR-0058 (not asked again): in a product the index lists only the rules that apply
to it (US-08), so citing a rule that does not reach the product fails like an unknown ID.

## User Scenarios & Testing *(mandatory)*

### User Story 1 - A review cites a rule that does not exist (Priority: P1)

A reviewer writes `GR-ERR-999` (a typo or an invented rule) in a finding's `Cites` cell.

**Why this priority**: ADR-0058's confirmation; a citation is the evidence of compliance only
when it names a real rule.

**Independent Test**: `scripts/tests/test_check_review_record.py`.

**Acceptance Scenarios**:

1. **Given** core's `policies/` and a `review.md` round whose finding cites `GR-ERR-999`,
   **When** CI `Review record` runs, **Then** it fails naming the record, the round, the finding
   and `GR-ERR-999`.
2. **Given** the same record citing `GR-ERR-001`, **When** it runs, **Then** it passes.
3. **Given** a product with `.factory/policies.md` that lists `GR-ERR-001` but not `GR-ERR-003`,
   **When** a round cites `GR-ERR-003`, **Then** it fails; citing `GR-ERR-001` passes.
4. **Given** a lean pull request whose description has a findings table citing `GR-LOG-999`,
   **When** it runs, **Then** it fails, whatever the verdict.

### User Story 2 - A product without the index (Priority: P2)

A product repository has no `.factory/policies.md` and no `policies/`.

**Why this priority**: the check must not pass silently where it cannot look the ID up.

**Independent Test**: `scripts/tests/test_check_review_record.py`.

**Acceptance Scenarios**:

1. **Given** no policy source at the head, **When** a round cites `GR-ERR-001`, **Then** the
   check fails and names `factory sync`.
2. **Given** no policy source, **When** no finding cites a `GR-` ID, **Then** the rest of the
   check is unchanged.

### Edge Cases

- A `Cites` cell with several values (`GR-ERR-001, ADR-0058`) is checked per `GR-` ID; other IDs
  (FR, ADR, `UX-`) are not this check's concern (axis `spec` reviews them).
- Text that is not of the form `GR-<DOM>-NNN` (`GR-ERR-1`, `GR-err-001`) is not an ID and is
  not checked.
- A table without a `Cites` column (an older record) has nothing to check.
- An earlier round citing an unknown ID fails too: the record is checked whole.

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: CI `Review record` MUST collect the `GR-<DOM>-NNN` IDs of the `Cites` column of
  every round of `review.md` (full path) and of the description's findings table (lean path).
- **FR-002**: It MUST read the known IDs at the head: the `### GR-…` headings of
  `policies/*/POLICY.md` when `policies/` exists, otherwise those of `.factory/policies.md`.
- **FR-003**: Each cited ID that is not known MUST be a problem naming where it is cited, the ID
  and the source read; a cited ID with no source MUST be a problem naming `factory sync`.
- **FR-004**: The checker's docstring, `docs/tech.md` and `skills/af-code-review/references/review-record.md`
  MUST describe the rule; `docs/roadmap.md` marks US-07 done.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: the script tests pass, among them `Cites: GR-ERR-999` fails and `Cites: GR-ERR-001`
  passes (ADR-0058 confirmation).
- **SC-002**: `uv run generator/factory_sync.py --check`, `check_doc_ids.py` and `check_roadmap.py`
  pass.

## Sources *(mandatory)*

| Source | Reference | Used for |
|---|---|---|
| Maintainer | session 2026-12-06, grilling of #188 | head as the source, all rounds and lean, missing index, FR-30 unchanged |
| ADR-0058, ADR-0041 | `docs/adr/` | cited IDs, the review record |
| FR-30 | `docs/requirements/requirements.md` | the checked review record |
| US-09 (#187) | `generator/factory/index.py` | `.factory/policies.md` lists the rules that apply as `### GR-…` |
