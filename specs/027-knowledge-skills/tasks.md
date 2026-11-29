# Tasks: Core knowledge skills

**Input**: `specs/027-knowledge-skills/` (spec, plan, research, quickstart).

## Phase 1: Setup

- [x] T001 Create issue #27 and branch `feat/27-knowledge-skills` (core extension script); feature grilling and clarify (spec, Clarifications)

## Phase 2: Skills (one per user story)

- [x] T002 [P] [US1] [US5] Write skills/af-grilling/SKILL.md (feature level, grounded input) and skills/af-grilling/references/product-level.md (glossary, domain model); LICENSE.txt with the upstream MIT notice
- [x] T003 [P] [US2] Write skills/af-requirements/SKILL.md (add, change = deprecate + append, status rules of the clarify session, lean path)
- [x] T004 [P] [US3] Write skills/af-adr/SKILL.md and skills/af-adr/assets/adr-template.md (MADR 4.0 as in docs/adr/); LICENSE.txt
- [x] T005 [P] [US4] Write skills/af-handoff/SKILL.md (decision sweep, handoff outside the repository); LICENSE.txt
- [x] T006 Validate each skill with `skills-ref` 0.1.1, descriptions ≤ 300 characters, `SKILL.md` < 120 lines, the tool-name search of quickstart (SC-001, SC-002, SC-004)
- [x] T007 Copy skills/af-{grilling,requirements,adr,handoff}/ to .claude/skills/ and run check_skill_copies.py

## Phase 3: Documentation

- [x] T008 [P] Update docs/structure.md (skills/ line), docs/tech.md (row "Knowledge skills"), docs/GLOSSARY.md (grounded input, handoff)
- [x] T009 [P] Add feature grilling (`af-grilling`) before `/speckit-specify` to the process rule in AGENTS.md (Checks section untouched)

## Phase 4: Polish

- [x] T010 Dry runs of quickstart (SC-003) in fresh sub-agent contexts; fix the skills; record the results for the pull request description
- [x] T011 Run every check of AGENTS.md "Checks" that applies offline
- [ ] T012 Commit locally; open the pull request and merge through the merge train only after the maintainer's yes

## Dependencies

T002–T005 independent → T006 → T007. T008, T009 independent of T002–T007.
T010 after T007. T011 after all, T012 last.
