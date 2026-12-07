# Tasks: Product sync workflow on a core release

**Input**: [spec.md](spec.md), [plan.md](plan.md)

Tests first in each part: write them, see them fail, then implement.

## Setup

- [x] T001 Spec, plan, tasks (spec Clarifications; plan Summary)

## Part A – product list

- [x] T010 Tests first: `scripts/tests/test_sync_products.py` – valid list; duplicate, two owners, `ai-factory-core`, bad name, unknown key, wrong schema, empty list; matrix and `--product` (found, unknown); preflight ok and missing with page, pages and names fixtures; the repository's own list passes (spec US3, FR-004, FR-005; plan D1)
- [x] T011 `scripts/ci/sync_products.py` and `.github/sync-products.json` (spec FR-004; plan D1)

## Part B – workflow

- [x] T020 Tests first: `scripts/tests/test_product_sync_workflow.py` – triggers (release published, dispatch inputs, no `pull_request*`/`push`), `contents: read`, pinned SHAs, `dry_run` default true, `--pr` only when not a dry run, secrets only in App-token steps, scoped token permissions, `fail-fast: false`, concurrency, no event data in `run:` blocks, core without persisted credentials, the resolve step run on fixture events (spec US1, US2, FR-001–FR-003, FR-006, FR-007; plan D2)
- [x] T021 `.github/workflows/product-sync.yml` (plan D2)
- [x] T022 CI: list format step in `Sources` (spec FR-009)

## Part C – merge train (#268 R4-1)

- [x] T030 Tests first: `scripts/tests/test_merge_pr_core_sync.sh` with a fake `gh` – no workflow at the base, the base's `pull_request_target` run, a `pull_request` run of `ci.yml`, a second check run of another app, none, an unreadable base; `test_merge_pr_body.sh` answers the new read (spec US4, FR-008; plan D3)
- [x] T031 `scripts/merge-pr.sh` rule; CI `Shell scripts` runs the new test (plan D3)

## Part D – documents

- [x] T040 `docs/runbooks/product-sync.md`, new `docs/runbooks/sync-app.md`, `docs/tech.md`, `docs/structure.md`, ADR-0064 sentence (spec FR-009; plan D4)

## Not in this feature

- SC-001 / ADR-0021 confirmation (vault F3.6): verified at release v0.2.0 (T-12 #204), not here.
