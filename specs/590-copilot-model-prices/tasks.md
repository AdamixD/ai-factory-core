---

description: "Task list: Copilot's model ids priced in the agent cost (#590)"
---

# Tasks: Copilot's model ids priced in the agent cost

**Input**: Design documents from `specs/590-copilot-model-prices/`

**Prerequisites**: plan.md, spec.md, research.md, data-model.md, contracts/model-prices.md, quickstart.md

**Tests**: requested by the spec (FR-005, grilling Q4): a new module `scripts/tests/test_model_prices.py`.

**Organization**: by user story; US1 and US2 are P1, US3 P2.

## Format: `[ID] [P?] [Story] Description`

## Phase 1: Setup

- [ ] T001 Create the test module `scripts/tests/test_model_prices.py` with its docstring (spec 590, run command), imports of `factory_dashboard` and `session_sources` from `scripts/`, the committed table `factory_dashboard.read_prices()` as a class constant, and a helper that derives the dotted twin of a Claude base id (`claude-<family>-<major>-<minor>` → `claude-<family>-<major>.<minor>`, none for `:fast` or an id without a minor version; data-model.md "Dotted twin".Which ids)

## Phase 2: Foundational

None: the table's schema and reader are unchanged (research R1).

## Phase 3: User Story 1 – A Copilot pull request shows its agent cost (P1) 🎯 MVP

**Goal**: a measured Copilot tool with `claude-opus-5.5` and `gpt-6-luna` gets a known cost from the committed table.

**Independent Test**: T002 passes on the committed table.

- [ ] T002 [US1] Tests in `scripts/tests/test_model_prices.py`: (a) the Copilot fixture of spec 495 (`scripts/tests/fixtures/session_sources/copilot/`), measured by `session_sources.measure` with the Copilot adapter on branch `feat/9-demo`, gets a cost from `factory_dashboard.tool_cost` with low ≤ high and no reason; (b) the `claude-opus-5.5` usage alone costs the same as the same usage keyed `claude-opus-5-5`; (c) the committed table has no problem (`price_problems`) and holds `gpt-6-luna` with `source` https://developers.openai.com/api/docs/pricing
- [ ] T003 [US1] Add the 12 dotted Claude twins to `scripts/model_prices.json`, each right after its dashed entry and equal to it (data-model.md "Dotted twin".Content)
- [ ] T004 [US1] Add `gpt-6-luna` to `scripts/model_prices.json` after the Claude entries (data-model.md "GPT-6 Luna": every key, `long_context.above_prompt_tokens`, `as_of`, `source`)

**Checkpoint**: T002 passes; the dashboard's tests (fixture table) are unchanged and pass.

## Phase 4: User Story 2 – An unpriced model stays visibly unknown (P1)

**Goal**: a model in neither spelling keeps the cost unknown with its id.

**Independent Test**: T005 passes.

- [ ] T005 [US2] Test in `scripts/tests/test_model_prices.py`: a measured Copilot tool with `gpt-6-sol` (and one that pairs `gpt-6-sol` with `claude-opus-5.5`) has low and high null and the reason `no price for model gpt-6-sol`

## Phase 5: User Story 3 – A rate update cannot split the twins (P2)

**Goal**: twins that differ, or a missing twin, fail the tests with the pair named.

**Independent Test**: T006 passes on the committed table and fails on a table with one changed twin rate.

- [ ] T006 [US3] Tests in `scripts/tests/test_model_prices.py`: every Claude base entry with a minor version has its dotted twin, every dotted Claude entry has its dashed twin, and each pair is equal (`subTest` per pair, so a failure names it); the helper's rule is checked on `claude-opus-5-5`, `claude-opus-5-5:fast`, `claude-opus-5` and `gpt-6-luna`

## Phase 6: Polish & Cross-Cutting

- [ ] T007 [P] Update the "Agent cost" paragraph of `docs/tech.md`: the dotted twins and the rule to update both (tested by `scripts/tests/test_model_prices.py`), GPT-6 Luna's source with its read date 2026-12-11 and the mapping "30m write" → `cache_write_5m`, "12h write" → `cache_write_1h` and the long-prompt tier above 272,000 tokens; drop "a Copilot cost is unknown until T-92 (#590) prices them"; the update procedure names OpenAI's page and the new test module
- [ ] T008 [P] Set T-92's row in `docs/roadmap.md` to `done` and its notes to what shipped (twins, GPT-6 Luna, spec 590)
- [ ] T009 Run the checks of quickstart.md and AGENTS.md "Checks" that this change touches: `python3 -m unittest discover -s scripts/tests -p 'test_*.py'`, `python3 scripts/ci/check_doc_ids.py --base origin/develop`, `python3 scripts/ci/check_sources.py`, `python3 scripts/ci/check_spec_artifacts.py --base origin/develop --head-branch "$(git branch --show-current)"`, `uv run generator/factory_sync.py --check`

## Dependencies & Execution Order

- T001 → T002, T005, T006 (same file, in order).
- T003, T004 (same file) after T002 is written, so the test fails first.
- T007, T008 independent of the code; T009 last.

## Parallel Opportunities

- T007 and T008 (different files) in parallel with each other and with US1–US3.

## Implementation Strategy

MVP: US1 (T001–T004) makes every Copilot cost of the verified record known. US2 and US3 add the guards; the
polish phase lands the docs and the roadmap row in the same pull request (constitution II).
