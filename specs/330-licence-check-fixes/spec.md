# Feature Specification: Licence check fixes from the first pilots (T-31)

**Feature Branch**: `chore/330-licence-check-fixes`

**Created**: 2026-12-08

**Status**: Draft

**Input**: Issue #330 (roadmap T-31, epic E4 #277) with its sub-issues #319 (MIT-CMU for Pillow)
and #324 (how a disjunctive licence such as pyphen's `GPL-2.0-or-later OR LGPL-2.1-or-later OR
MPL-1.1` is recorded). The licence check of the `fastapi` stack accepts common permissive
licences, records disjunctive licences in one checked shape, and its fixes reach existing
products through sync.

## Clarifications

### Session 2026-12-08 (feature grilling; the maintainer's answers relayed by the coordinating session)

- Q: (#319) Is MIT-CMU allowed at runtime? → A: yes: `MIT-CMU` joins the runtime permissive
  list of the `fastapi` stack and its tech section; the react check is unchanged.
- Q: (#324) How is a disjunctive licence with no allowed side recorded? → A: as a hand-reviewed
  exception per `name==version`, in a fixed shape the check verifies: the licence chosen (one
  side of the package's own licence expression), the reason, an evidence link to that
  version's LICENSE, who accepted it and the date. MPL-1.1 joins MPL-2.0 in the
  development-only list. No new runtime licence class.
- Q: How does a fix of the check reach existing products? → A: the check becomes a managed
  file (refreshed by sync, adopting the v0.2.x template content), and the exceptions move to the
  product-owned `api/licence-exceptions.toml`. A missing file means "no exceptions"
  (sync never creates product-owned files). The product-sync runbook explains how to move
  exceptions out of an edited old check.

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Pillow and pyphen pass without an undocumented workaround (Priority: P1)

A product with WeasyPrint depends on Pillow (`MIT-CMU`) and pyphen (GPL, LGPL or MPL-1.1).
Pillow passes the check as permissive. pyphen passes through one exception that says which
licence was chosen, why, where the evidence is, and who accepted it.

**Why this priority**: report-service run1 needed two hand-made exceptions in two different
shapes (#319, #324).

**Independent Test**: the managed tests run the check on fake distributions with these
licences and exceptions.

**Acceptance Scenarios**:

1. **Given** a runtime package licensed `MIT-CMU`, **When** the check runs, **Then** it passes.
2. **Given** a runtime package licensed `GPL-2.0-or-later OR LGPL-2.1-or-later OR MPL-1.1`
   and an exception choosing `MPL-1.1`, **When** the check runs, **Then** it passes. Without
   the exception it fails and names the package and the licence.
3. **Given** an exception whose chosen licence is not a side of the package's expression
   (an upgrade changed the licence), **When** the check runs, **Then** it fails and asks
   for a new review.
4. **Given** an exception that lacks a field, has a package that is not `name==version`, or
   has evidence that is not an `https://` link, **When** the check runs, **Then** it fails
   and names the entry.

---

### User Story 2 - Licence-list fixes reach every fastapi product by sync (Priority: P2)

Core changes the licence lists. The next sync brings the check to every `fastapi` product,
and the product's exceptions stay where they are.

**Why this priority**: #319 expected a core sync to bring the fix, but the check was a template
file that sync never touches.

**Independent Test**: `factory init --stack fastapi` writes the managed check, its tests and
the template exceptions file; the stack's managed list adopts the v0.2.x template content.

**Acceptance Scenarios**:

1. **Given** a new product, **When** init runs, **Then** `api/scripts/check_licenses.py` and
   `api/tests/test_check_licenses.py` are managed and `api/licence-exceptions.toml` is the
   product's.
2. **Given** a product made from v0.2.x with the unchanged template check, **When** it syncs,
   **Then** the check is taken over without a conflict.
3. **Given** a product without `api/licence-exceptions.toml`, **When** the check runs,
   **Then** it runs with no exceptions.

### Edge Cases

- A package without licence metadata and an exception: the exception holds; the chosen
  licence cannot be compared and is accepted as reviewed.
- A package listed twice in the exceptions file: refused.
- An exceptions file that is not valid TOML: the check fails and names the file.
- A product that added exceptions to the old check: sync reports a conflict; the runbook
  moves them.

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: The check MUST allow `MIT-CMU` at runtime and `MPL-1.1` for development tools.
- **FR-002**: The check MUST read exceptions from `licence-exceptions.toml` next to
  `pyproject.toml`, one `[[exception]]` per `name==version` with `package`, `licence`,
  `reason`, `evidence`, `accepted-by` and `accepted-on`. A missing file MUST mean none.
- **FR-003**: The check MUST refuse an exception whose `licence` is not one side of the
  package's own licence expression, an exception without a field, a package that is not
  `name==version`, evidence that is not an `https://` link, a duplicate, and an invalid file.
- **FR-004**: The check and its tests MUST be managed files of stack `fastapi`. The check
  MUST adopt the v0.2.x template content. The exceptions file MUST be a template file with
  core's certifi exception.
- **FR-005**: The stack's tech section, `docs/structure.md` and the product-sync runbook MUST
  describe the lists, the exception shape and the move from an edited old check.

### Key Entities

- **Licence exception**: a hand-reviewed acceptance of one package version under one chosen
  licence, with the reason, the evidence, who accepted it and when.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: A product with WeasyPrint needs at most one exception (pyphen) and none for
  Pillow.
- **SC-002**: Every exception has the same six fields, checked by CI.
- **SC-003**: The next core licence-list change reaches every `fastapi` product in its sync
  pull request without a manual step.

## Assumptions

- No live `fastapi` product edited the old check: report-service run1 is archived and run2
  inits from v0.3.0.
- ADR-0024's list is the react lint's; the `fastapi` list is documented in the stack's tech
  section (it already adds PSF-2.0), so ADR-0024 does not change.

## Sources *(mandatory)*

| Source | Reference | Used for |
|---|---|---|
| #330 | T-31, 2026-12-08 | scope, acceptance |
| #319 | report-service US-01; https://spdx.org/licenses/MIT-CMU.html | MIT-CMU |
| #324 | report-service run1 US-01 | disjunctive licence, exception shape |
| https://pypi.org/pypi/pillow/13.0.0/json | read 2026-12-08: `MIT-CMU` | Pillow's licence |
| https://pypi.org/pypi/pyphen/0.19.0/json | read 2026-12-08: `GPL-2.0-or-later OR LGPL-2.1-or-later OR MPL-1.1` | pyphen's licence |
| ADR-0024 | accepted | the licence gate, exceptions per version, legal approval |
| ADR-0021, ADR-0064 | accepted | managed files, sync adoption |
