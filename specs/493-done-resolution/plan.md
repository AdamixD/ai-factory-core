# Implementation Plan: tracker-sync resolves the tickets it moves to Done

**Branch**: `fix/493-done-resolution` | **Date**: 2026-12-10 | **Spec**: [spec.md](spec.md)

## Summary

Add a read-only `bootstrap` check "Resolution on Done" (a sample ticket's transition to Done per bot type, the
evidence of a post-function, the repository's unresolved Done tickets), and make `_move` read a ticket back after a
move to Done it could not resolve: a comment for every resolution, Done included, and an alarm when none is set.

## Technical Context

Python standard library only (a managed file, `stacks/common/stack.yaml`: products get it with the next release). No
new Jira operation: the check uses `search` and `transitions`, the read-back `get_issue`, all in `OPERATIONS` and the
pinned OpenAPI extract.

## Constitution Check

- English artefacts (VIII): yes. No new dependency, no generated file edited, docs in the same pull request.
- GR-SEC-004: no new output of the token; the tests use the fake Jira only.
- No new FR, NFR or ADR: the fix restores FR-49, spec 429 FR-007 and ADR-0081 "Resolutions".

## Design

| File | Change |
|---|---|
| `scripts/tracker_sync.py` | `bootstrap`: check `done` "Resolution on Done" after `resolutions` (`_done_resolution`; its searches and `Projection._search_jql` share the pager `_jql_pages`; at most `UNRESOLVED_MAX` unresolved tickets counted); `_move` → `_unresolved`: after a Done move without the field, `_get` the ticket; no resolution → comment and alarm, another resolution → comment; the module docstring |
| `scripts/tests/fake_jira.py` | JQL `issuetype = "…"`, `status != "…"`, `resolution IS [NOT] EMPTY`, `ORDER BY created DESC`; the synthetic `labelled` answer only for a search without those clauses |
| `scripts/tests/test_tracker_sync.py` | `DoneResolution`: the gaps, the passes and "not checked"; the ready trial project and the dry-run get a ticket per type (`person_ticket`) |
| `scripts/tests/test_core_jira_profile.py` | the runbook's stage 1 dry-run gets a ticket per type, so the new check is not "not checked" |
| `scripts/tests/test_tracker_sync_projection.py` | `DoneWithoutResolution`: comment and alarm, post-function, the field |
| `docs/tech.md` | "Bot `tracker-sync`": bootstrap's list, the resolution sentence, the fake |
| `docs/runbooks/jira-overlay.md` | step 2 (Resolution on the transition to Done), section 4, the alarm row, "Resolving tickets in Done" (the 115 of `AF`), the trial's finding |

Not touched: `generator/`, `.github/workflows/` (T-71 owns them), specs 424 and 429 (records of their features). A
Bug needs no roadmap row.

## Validation

| Scenario | Check | Result |
|---|---|---|
| US1/1–5 | `test_tracker_sync.py` `DoneResolution` | red at `631ae614` (bootstrap had no check `done`), pass (2026-12-10) |
| US2/1–3 | `test_tracker_sync_projection.py` `DoneWithoutResolution` | red at `631ae614` (no comment for Done, no alarm), pass |
| Acceptance of #493 | the tests above, `factory_sync.py --check` | pass: script tests 1368 (27 skipped), generator tests 387, `factory_sync --check` |

## Project Structure

### Documentation (this feature)

`specs/493-done-resolution/`: `spec.md`, `plan.md`, `tasks.md`, `review.md`.

## Complexity Tracking

None.
