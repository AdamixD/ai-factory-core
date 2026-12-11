---

description: "Tasks: the Copilot session source verified on a real Copilot-harness session (#495)"
---

# Tasks: The Copilot session source verified on a real Copilot-harness session

**Input**: Design documents from `specs/495-copilot-verified-source/`

**Prerequisites**: plan.md, spec.md, research.md, data-model.md, contracts/copilot-session-record.md, quickstart.md

**Tests**: requested (spec SC-001, SC-002; FR-009): the adapter's tests are rewritten on the rebuilt fixture.

**Organization**: by user story (spec.md); the fixture and the shared step rule are foundational.

## Format: `[ID] [P?] [Story] Description`

## Phase 1: Setup

- [X] T001 Confirm the baseline: run `python3 -m unittest discover -s scripts/tests -p 'test_session_sources.py'` and the execution-record, record-rules and review-record tests on the branch before any change; note the Copilot tests that encode the assumed format (`scripts/tests/test_session_sources.py`, class `CopilotAdapter`, and the `assumed format` reason at the cache-split tests)

## Phase 2: Foundational

**Purpose**: the step rule both adapters share, and the fixture every story's tests read.

- [X] T002 Move the step rule out of `scripts/session_sources/claude_code.py` into `scripts/session_sources/model.py` (`step_of(skill) -> str | None`: `speckit-<s>` gives `<s>`, `af-code-review` gives `review`, anything else none) and use it from `claude_code.py` unchanged in behaviour (data-model.md, Events: `step`)
- [X] T003 Rebuild the synthetic fixture `scripts/tests/fixtures/session_sources/copilot/session-state/` to the verified shape (contracts/copilot-session-record.md; every line with `type`, `data`, `id`, `timestamp`, `parentId`; subagent lines with `agentId` and `occurredAt`; usage under `data.usage` with `accounting.usageId`; SENTINEL strings only; model ids `claude-opus-5.5` and `gpt-6-luna` as in the skeleton): sessions `c1` (w1, `feat/9-demo`: prompts, main and subagent usage, `skill.invoked` `speckit-plan` user-invoked, `speckit-tasks` and `af-code-review` agent-invoked, `af-factory`, a `tool.execution_start` of `view`, a duplicate `usageId`, `session.shutdown` totals), `c2` (w1: only shutdown totals), `c3` (main checkout, no branch, no usage), `c4` (outside the repository), `c5` (`feat/10-other`, a usage event without cache counts); `workspace.yaml` per session with `id`, `cwd`, `branch` where recorded, `client_name: vscode-agent-host`
- [X] T004 [P] Replace the "ASSUMED FORMAT" notes in `scripts/tests/fixtures/session_sources/copilot/README.md` and `scripts/tests/fixtures/session_sources/README.md` with the verified versions (VS Code 1.150.0, Copilot runtime 1.0.122) and the rule that values are synthetic

**Checkpoint**: fixture and shared step rule ready.

## Phase 3: User Story 1 – Copilot work is measured from the real records (P1) 🎯 MVP

**Goal**: models, tokens, requests and time from the verified per-call usage; unknown with real reasons.

**Independent Test**: `CopilotAdapter` usage tests on the fixture.

- [X] T005 [US1] Rewrite the usage reading in `scripts/session_sources/copilot.py`: `PER_CALL = ("session.usage_record",)`; `_call_usage` reads only `data.usage` (`model`, `inputTokens`, `outputTokens`, `cacheReadTokens`, `cacheWriteTokens`, `accounting.usageId`) per data-model.md "Usage of one call"; drop `assistant.usage` and counts directly under `data` (research R2)
- [X] T006 [US1] Count each call once across the run by `accounting.usageId` in `scripts/session_sources/copilot.py` (research R3); keep the shutdown totals as the fallback only (research R4; data-model.md "Totals at shutdown")
- [X] T007 [US1] Activity per research R7 in `scripts/session_sources/copilot.py`: `user.message` without `agentId` is `human`; `assistant.*`, `tool.*`, `session.usage_record`, `skill.invoked`, `subagent.*` are activity; nothing else; a session without any activity event (an empty "New Chat": `session.start`, perhaps a `session.shutdown` appended at closing) is skipped silently, not a `records` gap (spec Edge Cases; analyze F1)
- [X] T008 [US1] Replace every "(assumed format)" gap reason and the module docstring in `scripts/session_sources/copilot.py` with reasons and text that name the verified record (data-model.md "Unknown fields of a session")
- [X] T009 [US1] Rewrite the usage tests of `CopilotAdapter` in `scripts/tests/test_session_sources.py`: per-model main usage (fresh input = input − cache read − cache write), requests one per event, the duplicate `usageId` counted once, the shutdown fallback of `c2`, no usage in `c3` as `null`, missing cache counts in `c5` as `null`, untimed and unreadable cases built in the verified shape, other branch and other repository, an empty session (`session.start` and `session.shutdown` only) not counted and no gap, active and waiting seconds; update the docstring and the cache-split test's `assumed format` reason

**Checkpoint**: US1 independently testable.

## Phase 4: User Story 2 – Spec Kit steps invoked in Copilot count (P2)

**Goal**: `skill.invoked` gives steps by both triggers; the gate sees them.

**Independent Test**: step tests of `CopilotAdapter`.

- [X] T010 [US2] Map `skill.invoked` `data.name` to `Event.step` with `step_of` (T002) in `scripts/session_sources/copilot.py`; remove `STEPS_REASON` (research R5)
- [X] T011 [US2] Step tests in `scripts/tests/test_session_sources.py`: `plan` (user-invoked), `tasks` and `review` (agent-invoked) at their first times; none from `af-factory` or the `view` call; a step a subagent invokes (`skill.invoked` with `agentId`) counts; no `steps` gap for Copilot; and `scripts/ci/record_rules.py` `step_states` on a record whose only measured tool is the fixture's Copilot object gives `invoked` for its steps and `not invoked` (not `unverified`) for the others (SC-004; analyze C1, U1)

## Phase 5: User Story 3 – Subagent work is told apart (P3)

**Goal**: `agentId` lines are the subagent's.

**Independent Test**: subagent tests of `CopilotAdapter`.

- [X] T012 [US3] Kind `subagent` for every line with `agentId` in `scripts/session_sources/copilot.py` (usage in the subagent share, its `user.message` not human); remove `SUBAGENTS_REASON` (research R6)
- [X] T013 [US3] Subagent tests in `scripts/tests/test_session_sources.py`: `gpt-6-luna` usage under `subagent`, `totals.all` = main + subagent, no `subagents` gap, active time unchanged by the subagent's events

## Phase 6: User Story 4 – The verified format is documented (P3)

- [X] T014 [P] [US4] `docs/tech.md`, "Session sources for the execution record": the verified format (contract), the versions checked (VS Code 1.150.0, Copilot runtime 1.0.122, Agents window, 2026-12-11), steps and subagents measured, each call once by `usageId`, the branch limit (research R8), model ids verbatim (research R10); "Invoked Spec Kit steps": drop "Copilot today"
- [X] T015 [P] [US4] `docs/structure.md`: the `session_sources/` line without "Copilot in an assumed format"
- [X] T016 [P] [US4] `docs/runbooks/copilot-harness-test.md`, "The Copilot session record": the T-73 run (versions, Agents window), the verified markers (usage, `skill.invoked` triggers, `agentId`, shutdown appended to older sessions), the one-line metadata-only method, the observation behind Bug #582
- [X] T017 [US4] Through the `af-adr` skill, ADR-0095 More Information (a note, not a change of the decision; analyze D1): one factual line that T-73 (#495) verified the Copilot format on 2026-12-11 (Copilot runtime 1.0.122) and `docs/tech.md` holds it (grilling Q1) in `docs/adr/ADR-0095-the-execution-record-measures-agent-work-through-one-session-source-adapter-per-tool.md`
- [X] T018 [US4] Through the `af-adr` skill, the proposed ADR-0108 refining ADR-0107 (ADR-0107 was accepted on 2026-12-11 and keeps its text; spec Clarifications, coordinator update): Copilot steps are measured since T-73, so a Copilot session's unseen steps fail like Claude Code's, in `docs/adr/ADR-0108-copilot-spec-kit-steps-are-measured-and-gated-like-claude-codes.md` and `docs/adr/README.md`
- [X] T019 [P] [US4] "Copilot today" in the comments of the managed `scripts/ci/record_rules.py` (`blind_tools`) and `scripts/ci/check_review_record.py` (module docstring), and in `skills/af-pr/SKILL.md` step 6; regenerate with `uv run generator/factory_sync.py`

## Phase 7: Polish

- [X] T020 Run every check of `AGENTS.md` "Checks" that this change touches (unit tests of `scripts/tests` and `generator/tests`, `factory_sync.py --check`, `check_doc_ids.py`, `check_sources.py`, `check_must_coverage.py --list`, `check_env_files.py`) and quickstart.md steps 1–3
- [X] T021 Confirm no value of the real skeleton beyond field names, types and model names reached the repository: `grep` the fixture and the diff for the skeleton's session id, usage ids and token counts (quickstart.md step 3)

## Dependencies & Execution Order

- T001 → T002, T003 (T004 parallel) → US1 (T005–T009) → US2 (T010–T011) and US3 (T012–T013) → US4 (T014–T019, mostly parallel) → Polish.
- US2 and US3 edit the same module as US1, so they follow it; US4's documents are independent of each other.

## Parallel Example

```text
T014, T015, T016, T019 (different files) after US3; T004 beside T003.
```

## Implementation Strategy

MVP is US1 (verified usage); US2 and US3 then lift the two gaps; US4 records the verification. One pull request.
