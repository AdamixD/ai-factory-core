---

description: "Task list for #640: a product on an older core merges its sync pull request through the train"
---

# Tasks: A product on an older core merges its sync pull request through the train (#640)

**Input**: Design documents from `specs/640-sync-from-older-core/`

**Prerequisites**: plan.md, spec.md, research.md, data-model.md, contracts/, quickstart.md

**Tests**: requested by the spec (each user story's Independent Test, SC-001, SC-002): workflow tests that read and
run the steps, and a replay on the real sync pull requests.

**Organization**: by user story. US1 and US2 change the same four steps, so they run in sequence; US3 is a separate
file.

## Format: `[ID] [P?] [Story] Description`

## Phase 1: Setup

- [X] T001 Confirm the baseline: `(cd scripts/tests && python3 -m unittest test_core_sync_job test_tracker_sync_workflow test_sync_exemption)` and `uv run generator/factory_sync.py --check` pass before any change

## Phase 2: Foundational

- [X] T002 Write the ADR (status `proposed`, refines ADR-0064 and ADR-0110; research D1–D5; number from the coordinator) with the `af-adr` skill in `docs/adr/ADR-0112-<slug>.md` and its index row at the end of the table in `docs/adr/README.md`

## Phase 3: User Story 1 – A product on `v0.3.5` merges its sync to `v0.4.1` (P1) 🎯 MVP

**Goal**: on a sync head the four exempting steps place core's helper at the branch's tag (FR-001, FR-003, FR-008).

**Independent Test**: the helper-source block, run with a stub `curl` in a throwaway repository, places the tag's
helper on a sync head and logs its source; the real diffs replay as `exempt=true` with the tag's helper.

- [X] T003 [US1] Tests first in `scripts/tests/test_core_sync_job.py` (class `ExemptionFromTheMergeBase` → helper source): the block of contracts/helper-source.md is present byte-identical in the four steps (`spec-artifacts`, `catalogue`, `review-record`, `review-summary`) before the check's `python3` line; run with a stub `curl` it places core's helper and logs `ai-factory-core vX.Y.Z` on a sync head, warns and places the merge base's on a failed download, places the merge base's on other heads, none without one (data-model.md Head branch, Helper source)
- [X] T004 [US1] Replace the base-copy lines with the helper-source block in `stacks/common/managed/ci.yml` (Spec artefacts) and its comment
- [X] T005 [US1] The same block in `stacks/common/managed/review.yml` (Review record, Review summary) and its comment
- [X] T006 [US1] The same block in `stacks/react/managed/ci.yml` (Catalogue) and its comment
- [X] T007 [US1] Regenerate core's copy `.github/workflows/review.yml` with `uv run generator/factory_sync.py`

## Phase 4: User Story 2 – A pull request still cannot change the rule for itself (P1)

**Goal**: no path places the head's helper; the repository is a constant; no token (FR-002).

**Independent Test**: the workflow tests reject a head copy, another repository, a token or a `${{ }}` in the block.

- [X] T008 [US2] Tests in `scripts/tests/test_core_sync_job.py`: the block names only `AdamixD/ai-factory-core`, has no `cp scripts/ci/sync_exemption.py`, no `secrets.`/`token`, no `${{`, and the version reaches the URL only after the `SYNC_BRANCH` regex; a branch like `sync/1-core-v1.2.3;x` is not a sync head (no download)
- [X] T009 [US2] Docstrings: `scripts/ci/sync_exemption.py` (where product CI takes it from), `scripts/ci/check_catalogue_changes.py`, `scripts/ci/check_review_record.py`

## Phase 5: User Story 3 – Relay never blocks a pull request before the overlay arrives (P2)

**Goal**: the relay passes with a notice without `scripts/tracker_sync.py` (FR-004).

**Independent Test**: the relay step in a directory without the bot exits 0 with the notice and no `gh` call.

- [X] T010 [P] [US3] Test in `scripts/tests/test_tracker_sync_workflow.py`: the relay without the bot, for `develop` and `main`
- [X] T011 [US3] The check before the tracker read in `stacks/common/managed/tracker-sync.yml` (job `relay`) and its header comment
- [X] T012 [US3] Regenerate core's copy `.github/workflows/tracker-sync.yml` with `uv run generator/factory_sync.py`

## Phase 6: Polish & Cross-Cutting Concerns

- [X] T013 [P] `docs/runbooks/product-sync.md` section 4: the helper's source; a subsection for a sync pull request of an older release that stays red (close it; the newer release's replaces it); FR-006
- [X] T014 [P] `docs/tech.md`: the exemption paragraph names the helper's source and the ADR
- [X] T015 Replay (quickstart section 2) on report-service #64 and formula-maker #106 and the block itself in a clone; record the results in the review and the pull request body
- [X] T016 Run the checks of `AGENTS.md` that the change touches (unit tests, generator tests, `factory_sync.py --check`, `check_must_coverage.py --list`, `check_doc_ids.py`, `check_sources.py`, spec artefacts, commits)

## Dependencies & Execution Order

- T001 → T002 → US1 (T003 → T004–T006 → T007) → US2 (T008 → T009) → polish.
- US3 (T010 → T011 → T012) is independent of US1/US2 (another file) and may run in parallel.
- T015 needs T004–T006; T016 last.

## Parallel Example

```text
T010 (relay test) alongside T003 (helper-source test); T013 alongside T014.
```

## Implementation Strategy

US1 alone unblocks the exempting checks (MVP); US2 pins the security property of the same block; US3 unblocks
`Relay`. All three ship together in `v0.4.1`.
