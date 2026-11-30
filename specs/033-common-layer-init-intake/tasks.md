# Tasks: Common product layer, `factory init` v0, `af-intake` and the `Sources` check

**Input**: `specs/033-common-layer-init-intake/spec.md`, `plan.md`.

## Phase 1: Setup

- [x] T001 Create issue #33 and branch `feat/33-common-layer-init-intake` (core extension script)
- [x] T002 Record the maintainer's decisions (spec, Clarifications; plan review)

## Phase 2: Foundation – generator roots and stack packages (US1)

- [x] T003 [US1] `generator/factory/profile.py`: `load_profile(source, target)`, `kind`, common layer globs for `kind: product`, `directory` required for stacks and used as glob prefix, `common` reserved (FR-002, FR-003) + update fixtures in `generator/tests/helpers.py`
- [x] T004 [US1] `generator/factory/__init__.py`, `factory_sync.py`: separate source and target roots, `--target` (FR-006); `skills.tree()` skips `evals/` (FR-008) + tests in `generator/tests/test_sync.py`
- [x] T005 [US1] Run sync in core; confirm that only `.claude/skills/af-*` changes come from new skills (SC-002)

## Phase 3: Common layer and init (US1)

- [x] T006 [P] [US1] `stacks/common/stack.yaml`, `stacks/common/template/` (registers, `.factory/factory.yaml` with tokens, `AGENTS.md`, `.gitignore`, `.gitattributes`, pull request template) and `stacks/common/managed/ci.yml` (FR-001, FR-002)
- [x] T007 [US1] `generator/factory/init.py`: inputs, validation and file plan with collision errors, token rendering, managed copies with modes, Spec Kit install, sync, git (FR-003, FR-005)
- [x] T008 [US1] `generator/factory_init.py`: CLI with TTY prompts and exit codes (FR-004)
- [x] T009 [US1] `generator/tests/test_init.py`: US1 scenarios 1–4 and edge cases with `--skip-speckit` (fixture stack with `directory: web`)

## Phase 4: Sources check (US3)

- [x] T010 [US3] `scripts/ci/check_sources.py`: register parsing and rules 1–6 of the plan, `--max-bytes` (FR-010)
- [x] T011 [US3] `scripts/tests/test_check_sources.py`: valid tree, absent directory, each defect

## Phase 5: Skill `af-intake` (US2)

- [x] T012 [US2] `skills/af-intake/scripts/archive.py` and `scripts/eml_to_md.py` + `scripts/tests/test_af_intake.py` (new ID, new version, refusal inside `docs/sources/`, EML headers and body)
- [x] T013 [US2] `skills/af-intake/SKILL.md` and `references/register.md` (FR-007, FR-009), written with the `writing-for-agents` guidance; validate with `skills-ref`
- [x] T014 [US2] `skills/af-intake/evals/evals.json` and `evals/files/` (PL DOCX, EN Postman, PL DOCX v2) + shape test (FR-008)
- [x] T015 [US2] Run sync; commit `.claude/skills/af-intake/` (without `evals/`)

## Phase 6: CI

- [x] T016 `.github/workflows/ci.yml`: jobs `Sources` and `Init smoke` (FR-010, FR-011)
- [x] T017 Local init smoke with network: init into a temporary directory, run the three product checks; time it (SC-001)

## Phase 7: Documentation and decisions

- [x] T018 [P] ADR-0022 and ADR-0023 (proposed) with index rows (`af-adr`) (FR-012)
- [x] T019 [P] Register: FR-01 `deprecated (→ FR-11)`, FR-11, FR-12 (`af-requirements`) (FR-012)
- [x] T020 [P] `docs/structure.md`, `docs/tech.md`, `AGENTS.md` (Checks): common layer, init, `af-intake`, `Sources`, `Init smoke` (FR-012)

## Phase 8: Verification

- [x] T021 Run `af-intake` evals with a fresh-context sub-agent on a product made by init; grade with `check_sources.py` and expectations; keep the record for the pull request (SC-003)
- [x] T022 Run every check from `AGENTS.md` (SC-004)
- [ ] T023 Open the pull request and merge through the merge train after the maintainer's yes (`af-merge`)

## Dependencies

T003 → T004 → T005; T006 ∥ T010 ∥ T012; T007 needs T004 and T006; T008 → T009;
T013 needs T012; T014 → T015; T016 needs T009 and T011; T017 needs T008 and T010;
T021 needs T015 and T017; T018–T020 any time after T002; T022 after all; T023 only
with approval.
