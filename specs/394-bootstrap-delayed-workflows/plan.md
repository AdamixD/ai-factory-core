# Implementation Plan: The bootstrap runbook expects delayed workflows

**Branch**: `fix/394-bootstrap-delayed-workflows` | **Date**: 2026-12-09 | **Spec**: [spec.md](spec.md)

## Summary

New product repositories started event-triggered workflows only hours after creation. The
runbook told the maintainer nothing, so the pilots investigated the Actions policy. Step 7 now
says what to expect and how to check, and step 2 advises against reusing a name renamed away the
same day.

## Constitution Check

| Principle | Result |
|---|---|
| I. Spec Kit path | Pass – full path (a template file under `stacks/`) |
| II. `docs/` living state | Pass – `docs/tech.md` (the first-push note); a Bug has no roadmap row |
| III. Stable IDs | Pass – no new ID |
| VI. `MUST` rules have checks | Pass – no rule changes; the documentation check is the regression check |

## Design

- `stacks/common/template/docs/runbooks/bootstrap.md`:
  - step 2, after `gh repo create`: the name advice, with the redirect and #394;
  - step 7, after the dispatch commands: the delay with both observations, the dispatched runs,
    a pull request without checks (train exit 4, push or reopen, run again), the ruled-out
    causes, and `gh run list --event push` and `--event pull_request`.
- `scripts/tests/test_bootstrap_runbook.py` (new): reads steps 2 and 7 by their numbers and
  checks the phrases of FR-001 and FR-002.
- `docs/tech.md`: the paragraph on the first push in the merge train section records the delay.

## Breaking change (ADR-0074)

Not breaking: documentation of a template file and a new core test.

## Tests

- Red: `scripts/tests/test_bootstrap_runbook.py` on `develop` (`852ba64`): three failures.
- Green: the same test; the init smoke and the checks of `AGENTS.md`.
