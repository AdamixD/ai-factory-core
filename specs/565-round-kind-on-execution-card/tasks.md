---

description: "Tasks: the round kind, scope, escalation and commit on the execution card (#565)"
---

# Tasks: The round kind, scope, escalation and commit on the execution card

**Input**: Design documents from `specs/565-round-kind-on-execution-card/`

**Prerequisites**: plan.md, spec.md, research.md, data-model.md, contracts/review-round.md, quickstart.md

**Tests**: included – the repository's checks require contract, unit and e2e tests (AGENTS.md "Checks"), and the
spec's Independent Tests name them.

**Organization**: by user story; the contract fields (Phase 2) serve every story.

## Format: `[ID] [P?] [Story] Description`

- **[P]**: can run in parallel (different files, no dependency on an incomplete task)
- **[Story]**: US1, US2, US3 of spec.md

---

## Phase 1: Setup

**Purpose**: nothing to initialise – the contract script, the application and their test suites exist.

- [X] T001 Run the baseline checks once before changing anything (`python3 -m unittest discover -s scripts/tests -p 'test_factory_dashboard.py'`; `npm --prefix dashboard ci && npm --prefix dashboard test`) and note failures that predate this branch

---

## Phase 2: Foundational (the contract's round fields)

**Purpose**: every story reads the five new fields of a round.

- [X] T002 Add contract tests for the round fields in `scripts/tests/test_factory_dashboard.py`: #553's shape (`TECHNICAL_REVIEW`) gives `review` 1, 2, 3, null, 4, `kind` null, null, null, `ci`, null, `reason` of round 4 verbatim, `scope` and `escalated` of round 5 verbatim; `TECHNICAL_LAST` gives `kind` `ci` and `base merge`; a malformed `Kind:` line gives `technical` with `reason` null; an empty `Scope:` / `Escalated:` gives null; `review` agrees with `check_review_record.counts` on every round (data-model.md `round.review`, `round.kind`, `round.reason`, `round.scope`, `round.escalated`)
- [X] T003 Implement the fields in `review_rounds` in `scripts/factory_dashboard.py` from `review_rules.rounds`, `counts` and `KIND` (no second parser; plan Design 1; data-model.md `round.review`, `round.kind`, `round.reason`, `round.scope`, `round.escalated`)
- [X] T004 Add the five required, nullable properties to `$defs.round` in `dashboard/dashboard.schema.json`, schema const stays 2 (contracts/review-round.md; data-model.md `round.kind` enum)
- [X] T005 Regenerate `dashboard/src/test/dashboard.fixture.json` with `DASHBOARD_FIXTURE_UPDATE=1 python3 -m unittest discover -s scripts/tests -p 'test_factory_dashboard.py'` and check the diff adds only the five null fields to rounds
- [X] T006 [P] Add the optional fields to `ReviewRound` and `"commit"` to `githubUrl` in `dashboard/src/domain/dashboard.ts` (data-model.md `round.*`; missing reads as null)

**Checkpoint**: the contract tests and the schema test pass; the application still type-checks.

---

## Phase 3: User Story 1 – A technical round reads as a technical round (Priority: P1) 🎯 MVP

**Goal**: the Review table labels every round as "Review round N" or "Technical – CI / base merge" with its
reason, and a summary says how many review and technical rounds the record has.

**Independent Test**: the card of #553's shape reads Review round 1, 2, 3, Technical – CI with its reason,
Review round 4, and "4 review rounds, 1 technical round".

- [X] T007 [P] [US1] Add the texts in `dashboard/src/lib/text/en.ts` and `dashboard/src/lib/text/pl.ts`: `execution.roundColumns.kind`, `execution.roundKind` (`review(n)`, `ci`, `baseMerge`, `technical`) and `execution.roundSummary(review, technical)` with plural forms
- [X] T008 [US1] Add unit tests in `dashboard/src/app/Delivery.test.tsx`: #553's shape served on PR #10 gives the five kind labels, the reason beneath the CI round and the summary line, in English and Polish
- [X] T009 [US1] Render the Kind column (label, reason beneath, wrapping) and the summary line in `Review` of `dashboard/src/features/delivery/ExecutionPage.tsx` (plan Design 4; data-model.md `round.kind`, `round.review`, `round.reason`)

**Checkpoint**: US1's unit tests pass.

---

## Phase 4: User Story 2 – Scope, escalation and commit are visible (Priority: P2)

**Goal**: each row shows its scope ("narrow" translated, other values verbatim, "–"), its escalation verbatim and
its short commit linked to the repository.

**Independent Test**: review round 4 of #553's shape shows "narrow", "1. Zgoda" and a link `a000005` to
`<repository>/commit/a000005`.

- [X] T010 [P] [US2] Add the texts `execution.roundColumns.scope`, `.escalation`, `.commit` and `execution.scopeNarrow` in `dashboard/src/lib/text/en.ts` and `dashboard/src/lib/text/pl.ts`
- [X] T011 [US2] Add unit tests in `dashboard/src/app/Delivery.test.tsx`: the scope ("narrow" / "wąski", a verbatim other value, "–"), the escalation verbatim and untranslated in Polish, the commit link with its URL and plain text without a repository URL
- [X] T012 [US2] Render the Scope, Escalation (wrapping) and Commit (`ExternalLink` mono, 7 characters) columns in `dashboard/src/features/delivery/ExecutionPage.tsx` (data-model.md `round.scope`, `round.escalated`, `round.sha`)

**Checkpoint**: US2's unit tests pass.

---

## Phase 5: User Story 3 – Other review sources and pages stay as they are (Priority: P3)

**Goal**: the lean and comment summaries and an older document keep working.

**Independent Test**: the lean card shows its line and no table; a document without the new fields renders its
rounds as review rounds with "–".

- [X] T013 [US3] Add unit tests in `dashboard/src/app/Delivery.test.tsx`: a round object without the five fields renders as "Review round <heading>" with "–" for scope and escalation and a summary with 0 technical rounds; the existing lean-line test keeps passing unchanged

**Checkpoint**: all unit tests pass.

---

## Phase 6: Polish & cross-cutting

- [X] T014 [P] Add an e2e state "execution card with a technical and an escalated round" in `dashboard/e2e/delivery.spec.ts` that serves #553's shape on PR #10 through `openDashboard`'s document change and scrolls the Review table into view
- [X] T015 [P] Describe the round fields (contract paragraph) and the card's Review columns and summary (execution card paragraph) in `docs/tech.md`, citing FR-37, ADR-0071 and spec 565
- [X] T016 [P] Record CR-026 (proposed; FR-37; Impact: amended in place on its acceptance as CR-008 and CR-025 were, on top of CR-025's wording from #589; T-90 #577 another edit of the row) in `docs/requirements/changes.md` through the `af-requirements` skill; FR-37's row in `docs/requirements/requirements.md` is not changed
- [X] T017 Run the checks of AGENTS.md that the change touches: the Python suite, `check_doc_ids.py`, `check_sources.py`, `check_spec_artifacts.py`, the dashboard lint, typecheck, unit tests, build and e2e (without baselines), and quickstart.md's check against core's own record of #553
- [X] T018 Render the execution card baselines in the pinned container (`npm --prefix dashboard run e2e:update`, amd64 emulation) and check that only execution card states changed (`docs/runbooks/visual-baselines.md`)
- [ ] T019 After the coordinator's first push, confirm the baselines with the branch's CI run; when it reports a difference, take CI's images with `npm --prefix dashboard run e2e:accept -- <run id>` (the runbook prefers CI's images over emulated ones)

---

## Dependencies & Execution Order

- Phase 2 (T002–T006) blocks every story: T002 before T003; T004 and T005 after T003; T006 independent.
- US1 (T007–T009) before US2 (T010–T012): both edit `ExecutionPage.tsx` and the same text files.
- US3 (T013) after US1 and US2 (it tests their fallback).
- T014–T016 after the stories; T017 after all code; T018 after T014; T019 needs a pushed branch's CI run, so it
  runs when the coordinator pushes.

## Parallel Opportunities

- T006 with T002–T005 (different files).
- T007 and T010 (texts) alongside T008 / T011 (tests) once T006 is done.
- T014, T015, T016 together.

## Implementation Strategy

MVP is US1 on top of Phase 2: it removes the #553 confusion. US2 adds the remaining fields, US3 guards the
fallbacks; then docs, the CR, the checks and the baselines.
