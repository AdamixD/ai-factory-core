# Tasks: Tool-neutral skills and agents

**Input**: Design documents from `specs/465-neutral-skills/` (spec.md, plan.md)
**Tests**: the eval case `en-one-at-a-time`, `factory_sync.py --check` and the search of SC-001.

## Format: `[ID] [P?] [Story] Description`

## Phase 1: User Story 1 – Review runs in either tool (P1)

- [X] T001 [US1] Add eval `en-one-at-a-time` in `skills/af-code-review/evals/evals.json`
- [X] T002 [US1] Describe the reviewers' start by intent with the sequential fallbacks in `skills/af-code-review/SKILL.md` step 5
- [X] T003 [P] [US1] Neutral rule names in `skills/af-code-review/references/axis-standards.md` and `axis-data.md`; model example note in `review-record.md`

## Phase 2: User Story 2 – The reviewer needs no preloaded skill (P1)

- [X] T004 [US2] Drop `skills:` and name the checklist file and the severity scale in `agents/af-reviewer.md`; update the sentence in `docs/tech.md`

## Phase 3: User Story 3 – No tool-specific paths or delegation names (P2)

- [X] T005 [P] [US3] Intent wording in `skills/af-grilling/SKILL.md` and `skills/af-merge/SKILL.md`
- [X] T006 [P] [US3] "as your agent invokes it" in `skills/af-grilling`, `af-triage`, `af-derive-model`
- [X] T007 [P] [US3] Generic trailer example of GR-GIT-002 in `policies/git/POLICY.md`

## Phase 4: User Story 4 – A worker may delegate (P2)

- [X] T010 [US4] Test that an agent with `tools: Read, Agent` syncs, in `generator/tests/test_agents.py`; add `Agent` to `TOOLS` in `generator/factory/agents.py`; list it in `docs/tech.md`

## Phase 5: Polish

- [X] T008 Regenerate with `uv run generator/factory_sync.py`; run the local checks and the checks of plan.md "Validation", with their results recorded there
- [X] T011 [US2] Test that `agents/af-reviewer.md` has no `skills:` and names its checklist and severities, in `generator/tests/test_agents.py`
- [X] T009 Roadmap row T-65 `in-progress` in `docs/roadmap.md`

## Dependencies

T008 after T001–T007.
