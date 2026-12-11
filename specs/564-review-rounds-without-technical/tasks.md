---

description: "Task list for Bug #564: Delivery's mean review rounds without technical rounds"
---

# Tasks: Delivery's mean review rounds without technical rounds

**Input**: Design documents from `specs/564-review-rounds-without-technical/`

**Prerequisites**: plan.md, spec.md, research.md, data-model.md, contracts/last-round.md, quickstart.md

**Tests**: requested by the spec (FR-007): a regression test of #553's shape and of a technical last round.

**Organization**: Tasks are grouped by user story to enable independent implementation and testing of each story.

## Format: `[ID] [P?] [Story] Description`

- **[P]**: Can run in parallel (different files, no dependencies)
- **[Story]**: Which user story this task belongs to (US1, US2)

## Phase 1: Setup

No setup: the generator, its tests and the review record check exist.

## Phase 2: Foundational

No foundational work: `review_rules.rounds` and `review_rules.counts` of
`scripts/ci/check_review_record.py` are the shared prerequisite and already exist (research.md R1).

## Phase 3: User Story 1 – The mean counts review rounds only (Priority: P1) 🎯 MVP

**Goal**: a merged pull request's `review.last.round` (source `record`) counts review rounds only,
and the window's `review.rounds.total` sums it.

**Independent Test**: a record shaped like #553's gives `last.round` 4 and adds 4, not 5, to the window's `rounds.total`.

- [X] T001 [US1] Add regression tests in `scripts/tests/test_factory_dashboard.py` (class `Delivery`): a record
  of #553's shape (review rounds 1–3, a `Kind: technical – ci: …` round, review round 4 with `Scope: narrow`
  and `Escalated:`) gives `review.last` `{"round": 4, "verdict": "pass"}` and, in the 90-day window of the
  scenario (with the lean #11 at 2 and #12 at 1), `review.rounds` `{"n": 3, "total": 7}` (8 before the fix); a
  record whose last two rounds are technical (`ci`, `base merge`) after two review rounds gives `last.round` 2; the existing record without technical rounds keeps its heading number (US1
  scenarios 1–3; data-model.md `factReview.last.round`). Run them and see them fail.
- [X] T002 [US1] In `scripts/factory_dashboard.py` `review_of_fact`, set `last.round` on the record path from
  `review_rules.counts(review_rules.rounds(text))[-1][0]`, reading `review.md` once for the findings and the
  count; keep `last.verdict`, `first_pass` and the `line` and `comment` branches unchanged (data-model.md
  `factReview.last.round`, `factReview.first_pass`; contracts/last-round.md; research.md R1–R3). Run T001 green.

**Checkpoint**: the mean on Delivery counts review rounds only.

## Phase 4: User Story 2 – The list and the card stay consistent (Priority: P2)

**Goal**: the execution card keeps every round under its heading number.

**Independent Test**: for #553's shape `review.rounds[].number` is `[1, 2, 3, 4, 5]`.

- [X] T003 [US2] Extend the #553-shape test in `scripts/tests/test_factory_dashboard.py` to assert
  `review.rounds[].number` is `[1, 2, 3, 4, 5]` with each round's verdict (data-model.md `factReview.rounds`).

**Checkpoint**: the card is unchanged; the list row reads the corrected `last.round` (no application change).

## Phase 5: Polish & Cross-Cutting Concerns

- [X] T004 [P] Add a `description` to `$defs/factReview/properties/last` `round` in `dashboard/dashboard.schema.json`:
  record – review rounds up to the last round, technical rounds (ADR-0071) not counted; line – the `Review:`
  line's round; comment – the comment's heading number (contracts/last-round.md). No shape change.
- [X] T005 [P] Update the Delivery paragraph of `docs/tech.md`: "mean review rounds" counts review rounds,
  technical rounds not counted (FR-37, FR-48, ADR-0071); the lean line counts every round; the review comment
  fallback names the last heading and may include technical rounds.
- [X] T006 Run the checks of quickstart.md: the whole Python suite, the dashboard lint, typecheck, tests and build,
  `python3 scripts/ci/check_doc_ids.py --base origin/develop` and `uv run generator/factory_sync.py --check`;
  build the document offline on this branch and confirm #553 reads `{"round": 4, "verdict": "pass"}`.

## Dependencies & Execution Order

- T001 → T002 (test first) → T003.
- T004 and T005 touch other files and can run beside T001–T003.
- T006 runs last.

### Parallel Opportunities

- T004 (`dashboard/dashboard.schema.json`) and T005 (`docs/tech.md`) in parallel with the story phases.

## Implementation Strategy

MVP is US1 (T001, T002): it fixes the metric. US2 is a guard that the card keeps its rounds. Polish
documents the meaning and runs the checks. One pull request delivers all of it.
