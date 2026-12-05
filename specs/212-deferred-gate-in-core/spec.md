# Feature Specification: Deferred-findings gate at core's stage moves

**Feature Branch**: `feat/212-deferred-gate-in-core`

**Created**: 2026-12-05

**Status**: Draft

**Input**: Issue #212 (type Task, T-16 of core's roadmap, epic E2 #182). Implements ADR-0059,
accepted by the maintainer on 2026-12-05 ("Akceptuję ADR-0059", #211, PR #213): the gate
`deferred-findings` of ADR-0054 applies at core's stage moves too, before the release `v0.1.0`
(T-01, #192).

## Clarifications

### Session 2026-12-05 (maintainer, grilling of #190)

- Q: Does the gate `deferred-findings` hold at core's stage moves too? → A: Yes, as in a product.
- Q: Implement it before the release `v0.1.0`? → A: Yes, before `v0.1.0`.
- Q: ADR, acceptance and implementation in one or separate pull requests? → A: Separate; this is
  the implementation.

## User Scenarios & Testing *(mandatory)*

### User Story 1 - The router holds core's stage on open deferred findings (Priority: P1)

The maintainer or an agent asks the router for the state of core while a deferred-findings issue
is open.

**Why this priority**: ADR-0059's decision; core's first stage move (KM2 → KM3) follows.

**Independent Test**: `scripts/tests/test_factory_status.py`.

**Acceptance Scenarios**:

1. **Given** core with `github.open_deferred` above zero, **When** `factory_status.py --json`
   runs, **Then** `gates` holds `deferred-findings` blocking `stage`, and the `next` entry for
   the findings says they are due at the next stage move.
2. **Given** core with `github.open_deferred` zero or `null`, **When** it runs, **Then** `gates`
   holds no `deferred-findings`.

### User Story 2 - The skills hold the gate in core (Priority: P1)

The maintainer asks `af-roadmap` to move core's stage, or `af-factory` what comes next, while a
deferred-findings issue is open.

**Why this priority**: the router reports the gate; `af-roadmap` enforces it (ADR-0054).

**Independent Test**: the evals `af-roadmap` `en-core-gate-deferred` and `af-factory`
`en-core-deferred` (fixture state `core-deferred`).

**Acceptance Scenarios**:

1. **Given** core with the tag `v0.1.0` and an open deferred-findings issue, **When** the
   maintainer asks to move to KM3, **Then** `af-roadmap` does not move the stage, names the issue
   and its findings and the three resolutions, and asks; it changes no issue.
2. **Given** the same state, **When** the maintainer asks what next, **Then** `af-factory` names
   the issue beside the next work and says it is due before core's stage moves.

### Edge Cases

- Without GitHub (`open_deferred` `null`) the router reports no gate; `af-roadmap` step 2 lists
  the issues with `gh` or stops, as in a product.
- The product behaviour is unchanged.

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: `scripts/factory_status.py` MUST report the gate `deferred-findings` (blocks
  `stage`) whenever `github.open_deferred` is above zero, in core as in a product, and the
  `next` entry MUST say the findings are due at the next stage move.
- **FR-002**: `af-roadmap` MUST hold the gate at core's stage moves (core section and step 2);
  `af-factory` and `references/status.md` MUST NOT exempt core.
- **FR-003**: `docs/tech.md` MUST describe the gate for products and core.
- **FR-004**: Evals MUST cover the gate in core for `af-roadmap` and `af-factory`.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: the script tests, `factory_sync --check`, `check_doc_ids.py` and
  `check_roadmap.py` pass.
- **SC-002**: the two new evals pass (`evals-results.md`).

## Sources *(mandatory)*

| Source | Reference | Used for |
|---|---|---|
| Maintainer | session 2026-12-05, grilling of #190 and "Akceptuję ADR-0059" | the decision and its timing |
| ADR-0059, ADR-0054 | `docs/adr/` | the gate and its amendment |
| #210, #213 | pull requests | the ADR and its acceptance |
