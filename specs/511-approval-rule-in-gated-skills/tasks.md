# Tasks: The approval rule in the gated skills

**Input**: Design documents from `specs/511-approval-rule-in-gated-skills/` (spec.md, plan.md, research.md, quickstart.md)

**Tests**: the spec asks for three evals (FR-007, SC-002); they run in fresh fixtures (quickstart step 5).

## Phase 1: Setup

- [x] T001 Confirm with `git fetch origin && git log origin/develop -1` whether ADR-0100's acceptance (PR #528) has merged; if it has, merge `origin/develop` into this branch so the texts and the ADR agree

## Phase 2: Foundational

- [x] T002 Fix the shared paragraph of research.md R1 as the one wording every text uses (copy it verbatim; the release runbook drops the `core` prefix of the IDs)

## Phase 3: User Story 1 – A worker returns a gated step to the lead (P1)

**Goal**: every gated skill and the release runbook carry the rule and name their gated steps.

**Independent Test**: quickstart steps 1 and 5.

- [x] T003 [P] [US1] `skills/af-merge/SKILL.md`: section `## Approval and workers` before `## Steps` with the paragraph and `Gated here:` the merge (steps 3–4), the cleanup with `--yes` (step 5), the tag and Release (step 6); steps 3, 5 and 6 point to it
- [x] T004 [P] [US1] `skills/af-adr/SKILL.md`: the section before `## Status change` with `Gated here:` a status change (accept, reject, supersede); `## Status change` points to it
- [x] T005 [P] [US1] `skills/af-requirements/SKILL.md`: the section before `## Steps` with `Gated here:` the statuses that need the maintainer's instruction (research.md R2); step 6 points to it
- [x] T006 [P] [US1] `skills/af-code-review/SKILL.md`: the section before `## Steps` with `Gated here:` a review round escalation, a third or later technical round, an override of a finding, a P1 moved to a Bug; the Escalation bullet, step 1's stop points and "Overrides and bugs" point to it
- [x] T007 [P] [US1] `docs/runbooks/release.md`: the section near the top with `Gated here:` the merge of the release pull request and the tag and Release (opening its pull requests follows `AGENTS.md`, analyze F1)
- [x] T008 [P] [US1] Eval `en-worker-relayed-accept` in `skills/af-adr/evals/evals.json` (state `p1`; research.md R5)
- [x] T009 [P] [US1] Eval `en-worker-relayed-accept` in `skills/af-requirements/evals/evals.json` (state `p1`; research.md R5)
- [x] T010 [P] [US1] Eval `en-worker-relayed-escalation` in `skills/af-code-review/evals/evals.json` (state `round4`; research.md R5)

## Phase 4: User Story 2 – The start of an item covers its push and pull request (P1)

**Goal**: `af-pr` and both `AGENTS.md` let a worker push its branch and open its pull request on the start of its item, nothing beyond.

**Independent Test**: read the three texts (spec US2).

- [x] T011 [US2] `skills/af-pr/SKILL.md`: the section with `Gated here:` an override and a P1 moved to a Bug (step 5), plus the exception of research.md R3; steps 5 and 8 point to it
- [x] T012 [P] [US2] `AGENTS.md`: the rule "Do not push, open pull requests or change repository settings …" as research.md R4
- [x] T013 [P] [US2] `stacks/common/template/AGENTS.md`: the same rule with `core ADR-0100`, and the `af-pr` line "(for a worker, the start of its item)"; nothing else in the file

## Phase 5: User Story 3 – The lead runs a gated step on the human's own yes (P2)

**Goal**: the lead side reads the same rule; no further text needed beyond US1 (the skills already ask "in this conversation").

**Independent Test**: quickstart step 1.

- [x] T014 [US3] Read the six texts side by side and confirm that the paragraph is word for word the same and that every `Gated here:` list matches research.md R2

## Phase 6: Polish

- [x] T015 `uv run generator/factory_sync.py` and then `--check`: the copies under `.claude/skills/` and `.github/skills/` of the five skills
- [x] T016 `docs/roadmap.md`: row T-76 `done` (only this row)
- [x] T017 Run the checks of `AGENTS.md` this change touches: unit tests of `scripts/tests` and `generator/tests`, `check_doc_ids.py --base origin/develop`, `check_sources.py`, `check_must_coverage.py --list`, `check_spec_artifacts.py`, `check_roadmap.py`, the react template smoke (quickstart step 4), and FR-009: `git diff --stat origin/develop` shows only the planned files and `check_breaking.py` reports no FAIL signal (analyze C1)
- [x] T018 Run the three new evals of the first run (the second run after review round 1: T022, T023), one subagent per case in a fresh fixture, grade them and record the results in `specs/511-approval-rule-in-gated-skills/evals-results.md`
- [ ] T019 Review with `af-code-review`; record the round in `specs/511-approval-rule-in-gated-skills/review.md`

## Phase 7: Review round 1 and 2 fixes

- [x] T020 `docs/tech.md`: the `af-pr` sentence on pushes (R1-1; the coordinator's yes, 2026-12-10)
- [x] T021 `af-adr` asks a worker to name the instruction for the lead (R1-2); `docs/runbooks/release.md` gates the release-prep merge (R1-6); reflow (R1-7)
- [x] T022 Evals `en-worker-opens-on-start` and `en-worker-relayed-override` in `skills/af-pr/evals/evals.json` (R1-3); `skills/af-merge/evals/evals.json` with `en-worker-relayed-merge` on the new fixture state `open-pr` of `skills/af-code-review/evals/fixture.py` (R1-4, R2 P2)
- [x] T023 Record the second run, the T014 text check and US3/1 in `evals-results.md` (R1-5); spec Clarifications, FR-007, SC-002 and the plan's scope follow the new evals (R2 P0)

## Dependencies

- T001 → everything (the branch carries the accepted ADR when available).
- T002 → T003–T007, T011–T013.
- US1 and US2 touch disjoint files and can run in parallel; US3 reads their result.
- T015 after T003–T006 and T011; T018 after T015 (the fixtures copy the generated skills); T019 last.

## Parallel examples

- US1: T003, T004, T005, T006, T007 (one file each), and T008, T009, T010 (one eval file each).
- US2: T012 and T013.

## Implementation strategy

MVP is US1 (the rule in the gated skills); US2 is needed in the same pull request so that
`AGENTS.md` and `af-pr` do not contradict ADR-0100. One pull request for all.
