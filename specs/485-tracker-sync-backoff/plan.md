# Implementation Plan: tracker-sync backoff and diagnostics

**Branch**: `fix/485-tracker-sync-backoff` | **Date**: 2026-12-10 | **Spec**: [spec.md](spec.md)

## Summary

Lengthen the shared retry loop of `scripts/tracker_sync.py` to 6 attempts with jitter, and add one helper that turns a
non-2xx answer into a diagnostic suffix for every message that ends a run.

## Technical Context

Python standard library only (a managed file, `stacks/common/stack.yaml`: products get it with the next release).
`sleep` is already injected through `main`, `Jira` and `GitHub`; `random.uniform` is patched in the tests.

## Constitution Check

- English artefacts (VIII): yes. No new dependency, no generated file edited, docs in the same pull request.
- GR-SEC-004: the suffix takes four named things from the answer and nothing from the request; the credential is
  removed from the text before it is cut.

## Design

| File | Change |
|---|---|
| `scripts/tracker_sync.py` | `ATTEMPTS = 6`; `_delay` doubles with `random.uniform(0.7, 1.3)`, capped by `DELAY_MAX = 60` (replaces `RETRY_AFTER_MAX`); `_cause(headers, body, secrets)` builds ` (ATL-TraceId: …; X-Request-Id: …; Retry-After: …; error: …)`; `Response.cause` holds it; `_request` appends it when it gives up, and the run-ending `TrackerError`s of non-2xx answers append `response.cause` |
| `scripts/tests/test_tracker_sync.py` | outage of 30 s at the shortest waits; the final message; a refusal that ends the run; no credential in any output |
| `scripts/tests/test_tracker_sync_projection.py`, `test_tracker_read.py` | a refused account names the cause; the injected outages use `ATTEMPTS`, not the number 4 |
| `docs/tech.md` | "Bot `tracker-sync`", the retry sentence |
| `skills/af-intake/evals/tracker_read_stub.py` | its "not compared" message imitates the new give-up |

Not touched: `.github/workflows/tracker-sync.yml`, `scripts/tests/test_tracker_sync_workflow.py` and the rest of
`docs/tech.md` (open PR #483 owns them). A Bug needs no roadmap row.

## Validation

| Scenario | Check | Result |
|---|---|---|
| US1/1, US1/2 | `test_tracker_sync.py` `Retries` | pass (2026-12-10) |
| US2/1–3 | `test_tracker_sync.py` `Diagnostics`, `test_tracker_sync_projection.py` `Refusals` | pass |
| Acceptance of #485 | the tests above and `factory_sync.py --check` | pass: script tests 1291 (27 skipped), generator tests 380, `factory_sync --check` |

## Project Structure

### Documentation (this feature)

`specs/485-tracker-sync-backoff/`: `spec.md`, `plan.md`, `tasks.md`, `review.md`.

## Complexity Tracking

None.
