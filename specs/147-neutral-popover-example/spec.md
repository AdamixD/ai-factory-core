# Feature Specification: Neutral example in the catalogue showcase popover

**Feature Branch**: `fix/147-neutral-popover-example`

**Created**: 2026-12-07

**Status**: Draft

**Input**: Issue #147 (T-06, split from #146 in the grilling of 2026-12-04).

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Every product can show the popover example (Priority: P2)

**Why this priority**: Every product inherits the catalogue showcase and its protected baselines (FR-20, FR-24, ADR-0037). The popover showed a price ("Cost per kilogram", "Raw materials at the prices of 2026-12-01, without packaging."), so a product that keeps no prices, such as the pilot ai-factory-formula-maker (its CR-002), showed money it does not model.

**Independent Test**: open `/catalogue` in the template, click "Open popover": the popover shows a definition with no price, currency or date of prices; the end-to-end test checks the new text and the state `popover open` matches its new baselines in CI.

**Acceptance Scenarios**:

1. **Given** the catalogue showcase, **When** the popover opens, **Then** it shows the title "Draft" and the description "A version you can still change. It goes for approval only when you submit it." and no price or currency.
2. **Given** the change, **When** CI runs `Template smoke` in the pinned container, **Then** the showcase states match the baselines accepted from CI (`docs/runbooks/visual-baselines.md`).

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: the popover example of `stacks/react/template/src/app/CatalogueShowcase.tsx` is a definition with no price or currency.
- **FR-002**: `stacks/react/template/e2e/catalogue.spec.ts` checks the new text; the baselines `popover-open-{light,dark}.png` (and any other showcase state the change moves) come from CI.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: `git grep -i "per kilogram\|prices of"` finds nothing in the template.
- **SC-002**: `Template smoke` passes with the new baselines.

## Sources *(mandatory)*

| Source | Reference | Used for |
|---|---|---|
| Issue #147 | "Neutral example in the catalogue showcase popover" | the problem and the done criteria |
| Issue #146 | grilling of 2026-12-04 | the split of T-06 |
| `docs/runbooks/visual-baselines.md` | FR-24, ADR-0037 | baselines from CI |
