# Feature Specification: Bootstrap runbook names the repository visibility

**Feature Branch**: `feat/127-bootstrap-visibility`

**Created**: 2026-12-07

**Status**: Draft

**Input**: Issue #127 (type Task, release v0.2.0). ADR-0046 makes pilot product repositories
public, but step 2 of the product bootstrap runbook creates the repository with `--private`
only. The runbook names the visibility instead; the rest of the bootstrap path (ADR-0042) does
not change.

## Requirements

- **FR-001**: Step 2 of `stacks/common/template/docs/runbooks/bootstrap.md` takes the
  visibility from the product profile, and asks the maintainer when the profile does not name it.
- **FR-002**: The runbook shows `gh repo create … --public` for a pilot with fictitious data
  (ADR-0046) and `--private` for any other product.
- **FR-003**: Secret scanning and push protection (ADR-0057) stay in step 2; the other steps
  (3 to 8) are unchanged.
- **FR-004**: A test fails when the runbook loses the ADR reference or either command.

## Success Criteria

- **SC-001**: A maintainer bootstrapping a pilot runs `--public`; a real product, `--private`.

## Sources *(mandatory)*

| Source | Reference | Used for |
|---|---|---|
| #127 | issue (Task, v0.2.0) | scope |
| ADR-0046, ADR-0042, ADR-0057 | `docs/adr/` | visibility by product type, bootstrap path, secret scanning |
