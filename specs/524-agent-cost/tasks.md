---
description: "Task list for spec 524: agent cost in USD on the execution card and on Delivery"
---

# Tasks: Agent cost in USD on the execution card and on Delivery (#524)

**Input**: Design documents from `specs/524-agent-cost/`

**Prerequisites**: plan.md, spec.md, research.md, data-model.md, contracts/

**Tests**: included – the spec's independent tests and FR-003 ask for them, and core's checks are tests
(constitution VI).

**Organization**: grouped by user story (spec.md); each phase is testable on its own.

## Format: `[ID] [P?] [Story] Description`

- **[P]**: can run in parallel (different files, no dependency on an unfinished task)
- **[Story]**: US1–US4 of spec.md

## Phase 1: Setup

**Purpose**: the price table every cost rule reads.

- [X] T001 Write the price table `scripts/model_prices.json` with the entries of research R1 (base, fast and
  the Haiku 5.5 long-prompt tier), `as_of` 2026-12-10 and the pricing page as `source`, in the shape of
  data-model.md "Price table" (fields `schema`, `version`, `currency`, `unit`, `models.<id>.input`,
  `.output`, `.cache_read`, `.cache_write_5m`, `.cache_write_1h`, `.as_of`, `.source`, `.long_context`)
- [X] T002 [P] Add `scripts/model_prices.json` to the `managed:` list of `stacks/common/stack.yaml` beside
  `scripts/factory_dashboard.py` (FR-002)

---

## Phase 2: Foundational

**Purpose**: the reader of the table and the contract fields both stories need.

- [X] T003 Add `read_prices()` and `price_problems()` to `scripts/factory_dashboard.py`: read
  `HERE / "model_prices.json"`; problems per data-model.md "Price table" (Problems row); return the table or
  the reason (`no price table`, `the price table is invalid: <first problem>`)
- [X] T004 [P] Test the committed table (the rules tests read the fixed table
  `scripts/tests/fixtures/model_prices.json` through `--prices FILE`) and the problems (missing rate, negative rate, bad `as_of`, non-https
  `source`, wrong schema or version, incomplete `long_context`, unknown key) in
  `scripts/tests/test_factory_dashboard.py` (FR-003)
- [X] T005 Extend `dashboard/dashboard.schema.json`: `$defs/cost` (data-model.md `cost.low`, `cost.high`,
  `cost.as_of`, `cost.reason`), `usageTool.input_tokens`, `.output_tokens`, `.cache_read_tokens`,
  `.cache_write_tokens`, `.cost`, `usage.cost`, `window.cost` (`total`, `median`, `n`, `without`, `reason`)
  and data-model.md `delivery.prices.available`, `delivery.prices.reason`, `delivery.prices.as_of`, all
  required, `additionalProperties: false`
- [X] T006 [P] Mirror the schema in `dashboard/src/domain/dashboard.ts` (types `Cost`, `CostRange`,
  `WindowCost`, `Prices`; new fields of `UsageTool`, `Usage`, `Window`, `Delivery`) and update
  `dashboard/src/test/dashboard.fixture.json` so it validates (its one record prices as a range; the
  exact, unknown and n 0 states mutate it in the tests, as the other states do)

**Checkpoint**: the table loads and validates; the contract describes the fields.

---

## Phase 3: User Story 1 – The execution card shows what a pull request's agents cost (P1) 🎯 MVP

**Goal**: per tool the four token kinds and the cost, and the pull request's total with the estimate label.

**Independent Test**: a document built from a synthetic record and the table shows hand-computed costs on the
card.

### Tests for User Story 1

- [X] T007 [P] [US1] Tests in `scripts/tests/test_factory_dashboard.py`: an exact Opus 5.5 cost; a record
  without the split (range 5 m / 1 h); a Haiku 5.5 tier range; a `<id>:fast` model; a model without a price;
  a tool with `models: null`; a measured Copilot tool with unknown tokens (total unknown naming it); a tool
  with status `none` (not counted); no table and an invalid table (every cost unknown, `prices.available`
  false); a `Usage:` line (no split, cost unknown); a zero-token tool costs 0; two builds with two tables
  change the cost and leave the record file unchanged (SC-003); every built document validates against the
  schema
- [X] T008 [P] [US1] Vitest for the money and cost text helpers (exact, range, "< $0.01", unknown, Polish
  formatting) – written in `dashboard/src/app/Delivery.test.tsx`, where the card renders them

### Implementation for User Story 1

- [X] T009 [US1] Implement the tool cost of data-model.md "Tool cost computation" in
  `scripts/factory_dashboard.py` (`model_cost()`, `tool_cost()` in integer micro-dollars; `cost.as_of` the
  earliest entry used) and add the token split and `cost` to `record_tool()` (data-model.md
  `usage.tools[].input_tokens` … `.cost`)
- [X] T010 [US1] Add `usage.cost` (data-model.md `usage.cost` cases) to `usage_from_record()`,
  `usage_from_line()` and `no_usage()` in `scripts/factory_dashboard.py`, and data-model.md
  `delivery.prices.available`, `delivery.prices.reason`, `delivery.prices.as_of` to `build_delivery()`; pass the table through `build()` once per build
- [X] T011 [P] [US1] Money helpers in `dashboard/src/features/delivery/values.tsx`: `useMoney()` (USD via
  `useFormat().number` with `style: "currency"`, "< $0.01" below a cent) and `useCost()` (range "a–b",
  unknown)
- [X] T012 [P] [US1] Texts in `dashboard/src/lib/text/en.ts` and `pl.ts`: the four token columns, Cost, the
  total line, the estimate label with its date, the subscription note, the unknown cost with its reason
- [X] T013 [US1] The card's usage part in `dashboard/src/features/delivery/ExecutionPage.tsx`: replace the
  Tokens column with Input, Cache read, Cache write, Output; add Cost; under the table the total cost with the
  label (`usage.cost.as_of`) and the note
- [X] T014 [US1] End-to-end: card states with an exact, a range and an unknown cost in
  `dashboard/e2e/delivery.spec.ts` (and its scenario data in `dashboard/e2e/scenario.ts` or `state.ts`), axe
  passing

**Checkpoint**: the card shows tokens by kind and costs; MVP.

---

## Phase 4: User Story 2 – Delivery shows the cost of a window (P2)

**Goal**: the window's total and median cost per merged pull request with n and the number without a cost.

**Independent Test**: three merged pull requests ($10, $20–$24, none) give total $30–$34, median $15–$17,
n 2, without 1.

### Tests for User Story 2

- [X] T015 [P] [US2] Window tests in `scripts/tests/test_factory_dashboard.py`: the spec's example, n 0, a
  window without a start (`reason: no release tag`), open pull requests not counted, the even-sample median
  rule on micro-dollars
- [X] T016 [P] [US2] Vitest in `dashboard/src/app/Delivery.test.tsx`: the cost tiles with n and without, "No
  sample" for n 0, the merged table's Cost column

### Implementation for User Story 2

- [X] T017 [US2] `window.cost` (data-model.md `window.cost.total`, `.median`, `.n`, `.without`, `.reason`) in
  `delivery_window()` of `scripts/factory_dashboard.py`
- [X] T018 [US2] The cost section (two tiles, label dated `delivery.prices.as_of`, the note, the table's
  reason when unavailable) and the Cost column of the merged table in
  `dashboard/src/features/delivery/DeliveryPage.tsx`, texts in `en.ts` and `pl.ts`
- [X] T019 [US2] End-to-end: the cost section of Delivery in `dashboard/e2e/delivery.spec.ts`

**Checkpoint**: Delivery shows the window's cost.

---

## Phase 5: User Story 3 – The session sources record the split and fast mode (P2)

**Goal**: additive usage fields `cache_write_5m_tokens`, `cache_write_1h_tokens`; fast calls under
`<id>:fast`.

**Independent Test**: synthetic Claude Code files with and without `cache_creation` and with `speed: fast`.

### Tests for User Story 3

- [X] T020 [P] [US3] Tests in `scripts/tests/test_session_sources.py`: the split summed per model and part;
  a call without `cache_creation` makes the split null; a call with no cache write gives 0/0; a fast call
  under `<id>:fast`; tokens unknown masks the split; Copilot's split null
- [X] T021 [P] [US3] Tests in `scripts/tests/test_execution_record.py`: a record written with the new fields
  and an old record without them both pass `problems()`; the `Usage:` line shows `<id>:fast` in its models

### Implementation for User Story 3

- [X] T022 [US3] `Usage` gains `cache_write_5m_tokens`, `cache_write_1h_tokens` (data-model.md "Usage block")
  and `SPLIT_FIELDS` in `scripts/session_sources/model.py`
- [X] T023 [US3] Mask the split with the tokens in `_unknown_names()` of
  `scripts/session_sources/aggregate.py`
- [X] T024 [US3] Read `cache_creation` and key fast calls `<id>:fast` in
  `scripts/session_sources/claude_code.py`
- [X] T025 [P] [US3] Set the split to null in every `Usage` of `scripts/session_sources/copilot.py` (the
  split fields default to null, so Copilot's usage needs no change beyond a comment)

**Checkpoint**: new records carry the split; old ones stay valid.

---

## Phase 6: User Story 4 – Durations on the card read sensibly (P3)

**Goal**: "< 1 min" below a minute; commit-measured starts labelled "end of step, approximate".

**Independent Test**: a card whose steps are one second apart from commits.

- [X] T026 [P] [US4] Text test in `dashboard/src/lib/text/text.test.ts`: `duration(0, 0, 0)` reads "< 1 min" in
  both languages
- [X] T027 [US4] `duration` and `execution.commits` in `dashboard/src/lib/text/en.ts` and `pl.ts`
- [X] T028 [US4] End-to-end: a step under a minute from commits in `dashboard/e2e/delivery.spec.ts`

**Checkpoint**: no "0 min" anywhere.

---

## Phase 7: Polish & Cross-Cutting

- [X] T029 Visual baselines of the changed screens from the pinned container
  (`npm --prefix dashboard run e2e:update`), only `dashboard/e2e/__screenshots__/`
- [X] T030 ADR-0106 (proposed) with the `af-adr` skill and its row in `docs/adr/README.md`
- [X] T031 CR-025 (proposed) with the `af-requirements` skill in `docs/requirements/changes.md` (FR-37, FR-38
  amended as it says; their status unchanged)
- [X] T032 [P] `docs/tech.md` (dashboard contract, execution record, session sources, the price table and its
  update procedure) and `docs/structure.md` (the managed file)
- [X] T033 [P] Roadmap row US-51 to `done` with #524 in `docs/roadmap.md`
- [X] T034 Run the checks of `AGENTS.md` ("Checks") that apply: unit tests, generator tests, `factory_sync
  --check`, `check_doc_ids`, `check_sources`, `check_must_coverage --list`, the dashboard lint, typecheck,
  tests, build and e2e, the react init smoke (the managed file reaches a product)
- [X] T035 Validate quickstart.md steps 1–5

---

## Dependencies & Execution Order

- Setup (T001–T002) → Foundational (T003–T006) → stories.
- US1 (T007–T014) needs T003–T006. US2 (T015–T019) needs T009–T010 (per-pull-request cost). US3
  (T020–T025) is independent of US1/US2 (records without the split already give ranges). US4 (T026–T028) is
  independent of all.
- Polish after the stories; T029 after every UI task; T034 last but one.

## Parallel Opportunities

- T002 with T003; T004 with T005; T006 with T007.
- US3 and US4 can run beside US1.
- Within US1: T008, T011, T012 together; T007 beside them.

## Implementation Strategy

1. MVP: Phases 1–3 (the card's cost).
2. Add US2 (Delivery), then US3 (exact costs for new records), then US4.
3. Records and docs, baselines, checks.
