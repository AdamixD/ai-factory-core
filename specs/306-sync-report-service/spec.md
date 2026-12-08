# Feature Specification: Product sync reaches report-service

**Feature Branch**: `chore/306-sync-report-service`

**Created**: 2026-12-07

**Status**: Draft

**Input**: Task #306: add `AdamixD/ai-factory-report-service` to `.github/sync-products.json` (FR-07, ADR-0021, ADR-0064, spec 266).

## Clarifications

### Session 2026-12-07

- Q: Is the `ai-factory-sync` App installed on the repository? → A: yes, the maintainer
  confirmed it on 2026-12-07 (`docs/runbooks/sync-app.md` §2). Without it the preflight of
  `Product sync` fails for every product, naming the repository.
- Q: Does report-service need a sync now? → A: no: it is synced to `v0.2.1` by hand
  (`docs/runbooks/product-sync.md` §1); the entry makes the next release (`v0.3.0`) sync it.
- Q: Do docs change? → A: no: `docs/` names the list, not its entries.

## User Scenarios & Testing *(mandatory)*

### User Story 1 - A core release syncs report-service (Priority: P1)

**Why this priority**: without the entry the product drifts from core on every release.

**Independent Test**: `python3 scripts/ci/sync_products.py matrix` lists both products.

**Acceptance Scenarios**:

1. **Given** the list on `develop`, **When** a core Release is published, **Then** `Product sync` runs one job for formula-maker and one for report-service and the preflight passes.

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: `.github/sync-products.json` lists `AdamixD/ai-factory-report-service` after `AdamixD/ai-factory-formula-maker`, same owner.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: `python3 scripts/ci/sync_products.py check` passes and `matrix` has two entries.
- **SC-002**: the preflight of `Product sync` passes with the new list: a dry-run dispatch for report-service after the merge (`docs/runbooks/sync-app.md` §4 step 3), or the run of the next core release.

## Sources *(mandatory)*

| Source | Reference | Used for |
|---|---|---|
| Issue #306 | body, 2026-12-07 | the change and its done condition |
| Maintainer | confirmation relayed by the coordinating session, 2026-12-07 | the App installation on report-service |
| Runbook | `docs/runbooks/sync-app.md` §2, §4 | the order: install the App, then add the entry |
| Local run | `sync_products.py check` and `matrix` on `d714416`, 2026-12-07: `Product list: ok (2 product(s))`; the matrix lists formula-maker and report-service | SC-001 |
