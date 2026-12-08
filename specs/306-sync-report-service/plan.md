# Implementation Plan: Product sync reaches report-service

**Branch**: `chore/306-sync-report-service` | **Date**: 2026-12-07 | **Spec**: [spec.md](spec.md)

## Summary

One entry in `.github/sync-products.json` (`docs/runbooks/sync-app.md` §4, step 2).

## Constitution Check

| Principle | Result |
|---|---|
| I. Spec Kit path | Pass – full path (`.github/`) |
| II. `docs/` living state | Pass – no doc names the entries |
| III. Stable IDs | Pass – no new ID |

## Design

- `.github/sync-products.json`: append `{"repository": "AdamixD/ai-factory-report-service"}`.
- Not changed: the workflow, `scripts/ci/sync_products.py`, the runbooks.
- Verification (SC-002): the preflight cannot be checked before the merge without a dispatch from the work branch, which this session may not run (the App installation is not readable with a user token). After the merge the maintainer dispatches `Product sync` with tag `v0.2.1`, `product` = report-service and `dry_run` true (`docs/runbooks/sync-app.md` §4 step 3), or the `v0.3.0` release run checks it; a failing preflight names the repository and is fixed by installing the App or removing the entry (§6).
