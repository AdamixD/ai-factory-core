# Tasks: Stage skills P0–P3, skill selection per profile and the contract canon check

**Input**: `specs/041-stage-skills-p0-p3/spec.md`, `plan.md`, `research.md`.

## Phase 1: Setup

- [x] T001 Create issue #41 and branch `feat/41-stage-skills-p0-p3` (core extension script)
- [x] T002 Record the maintainer's decisions (spec, Clarifications) and the validator pin (research.md)

## Phase 2: Skill selection (US1)

- [x] T003 [US1] `generator/factory/profile.py`: `Profile.kind`, `parse_scope()` (selectors `org`, `kind:`, `stack:`, `type:`; space-separated; known stacks), `Profile.selects()` over a selector list (FR-001)
- [x] T004 [US1] `generator/factory/policies.py`: scope validated through `parse_scope()` (same grammar and errors) (FR-001)
- [x] T005 [US1] `generator/factory/skills.py` (`Skill.scope` from `metadata.scope`, default `org`, validated) and `targets/claude.py` (render only selected skills) (FR-001)
- [x] T006 [US1] `generator/tests/test_sync.py` and `test_policies.py`: US1 scenarios 1–4, a `kind:` policy, OR of two selectors (FR-012)
- [x] T007 [US1] `skills/af-intake/SKILL.md` `metadata.scope: "kind:product"`; `uv run generator/factory_sync.py` drops core's `.claude/skills/af-intake/` (FR-002)

## Phase 3: Managed checks (US2, US5)

- [x] T008 [P] [US2] `scripts/ci/check_roadmap.py` (plan §2, FR coverage) (FR-004)
- [x] T009 [P] [US2] `scripts/tests/test_check_roadmap.py`: valid roadmap, absent file, US2 scenarios 3, 4, 5, each rule naming the line (FR-012)
- [x] T010 [P] [US5] `scripts/ci/check_contract.py` (plan §5) (FR-007)
- [x] T011 [P] [US5] `scripts/tests/test_check_contract.py`: US5 scenarios 1–5 with temporary git repositories and a fake validator, deleted draft, `docs/sources/` excluded, no base on push; real validator when `uvx` is available (FR-012)
- [x] T012 [US2] [US5] `stacks/common/stack.yaml` (managed scripts), `managed/ci.yml` (jobs `Roadmap`, `Contract`), `template/AGENTS.md` (checks), `template/docs/structure.md` (new `docs/` files, canon check); core CI `Init smoke` runs both checks (FR-004, FR-007, FR-011)

## Phase 4: Skills (US2, US3, US4, US6)

- [x] T013 [P] [US2] `skills/af-roadmap/` SKILL.md and `references/roadmap-format.md`, scope `kind:product` (FR-003)
- [x] T014 [P] [US3] `skills/af-prototype/` SKILL.md, `references/build.md`, `references/acceptance-record.md`, scope `stack:react` (FR-005)
- [x] T015 [P] [US4] `skills/af-derive-model/` SKILL.md, `references/data-model-format.md`, `references/contract-rules.md`, scope `kind:product` (FR-006)
- [x] T016 [P] [US6] `skills/af-grilling/references/product-level.md` (three-column glossary, bilingual questions, roadmap at the P0 → P1 gate); core `docs/GLOSSARY.md` migrated (FR-009)
- [x] T017 [US2] [US3] [US4] `evals/evals.json` (+ `files/`) for the three skills, three to five cases each, per the clarifications (FR-008)
- [x] T018 Skills review against `writing-for-agents` rules (each SKILL.md under 500 lines, steps with "Done when", formats only in `references/`); `uv run generator/factory_sync.py` (FR-002)

## Phase 5: Template (US7)

- [x] T019 [US7] `stacks/react/template/src/app/bootstrap.tsx` + `bootstrap.test.tsx`; `src/main.tsx` uses it (FR-010)

## Phase 6: Documents

- [x] T020 [P] Register rows FR-14, FR-15, FR-16, NFR-09 (`proposed`) (FR-011)
- [x] T021 [P] ADR-0025 and ADR-0026 (`proposed`, MADR 4.0) + index rows (FR-011)
- [x] T022 [P] Core `docs/structure.md` (skills and scopes, scripts), `docs/tech.md` (validator pin), `AGENTS.md` (scope rule) (FR-011)

## Phase 7: Verification

- [x] T023 Every check in `AGENTS.md` green, including the `Init smoke` steps (run locally) and the template smoke (SC-004)
- [x] T024 Run the evals with sub-agents in fresh products; record `evals-results.md`; fix or log follow-ups for failed cases (FR-008, SC-001)
- [x] T025 Commit (Conventional Commits with `#41`, `Co-Authored-By`); no push without approval

## Dependencies

T003 → T004 → T005 → T006 → T007; T008–T011 in parallel; T012 after T008 and T010;
T013–T016 in parallel after T005 (scopes); T017 after T013–T015 and T012 (evals need
the checks in products); T018 after T017; T019 independent; T020–T022 independent;
T023 after all implementation; T024 after T023.
