---
description: "Tasks of US-43: Spec Kit for GitHub Copilot"
---

# Tasks: Spec Kit for GitHub Copilot

**Input**: Design documents from `specs/463-speckit-copilot/`

**Prerequisites**: plan.md, spec.md, research.md, data-model.md, quickstart.md

**Tests**: the spec asks for checks (FR-005, FR-009, SC-002, SC-005), so the generator, exemption
and init smoke tests are tasks.

## Format: `[ID] [P?] [Story] Description`

- **[P]**: can run in parallel (different files, no dependencies)
- **[Story]**: the user story of spec.md the task serves

## Phase 1: Setup

- [x] T001 Move the pin to Spec Kit 1.5.0 with both integrations in `.factory/speckit.lock.json` (data-model.md `Spec Kit pin.version`, `.tag`, `.commit`, `.released`, `.integrations`)

## Phase 2: Foundational (the install sequence and the managed paths)

- [x] T002 Implement the install sequence of data-model.md (`Install sequence`, steps 1–6) in `install_speckit` of `generator/factory/init.py`, with the docstring naming the written paths
- [x] T003 [P] Add `.github/skills/speckit-*/**` to `SPECKIT_PATHS` (data-model.md `Managed Spec Kit paths.include`) and walk `.github/skills` beside `.claude/skills` in `owned` and `ignored` of `generator/factory/speckit.py`, treating a linked `.github` or `.github/skills` like a linked `.claude`
- [x] T004 [P] Mirror the `SPECKIT_PATHS` constant in `scripts/ci/sync_exemption.py`
- [x] T005 [P] Run the same install sequence in `fresh_install` and read the extension skills of every integration's skills directory (data-model.md `Skills directories by integration`) in `extension_files` of `scripts/ci/check_speckit_drift.py`; update the module docstring
- [x] T006 Update the install-order tests for two integrations (and keep the one-integration order) in `generator/tests/test_init.py`

**Checkpoint**: `install_speckit`, product sync and the drift check follow one sequence; a generator test keeps the drift check's copy equal (review R1-3).

## Phase 3: User Story 1 – Spec Kit commands in a new product's Copilot harness (P1) 🎯 MVP

**Independent test**: quickstart.md step 2.

- [x] T007 [P] [US1] Add `stacks/common/template/.vscode/settings.json` (data-model.md `.vscode/settings.json`) and `!.vscode/settings.json` in `stacks/common/template/.gitignore`
- [x] T008 [US1] Assert in the init smoke of `.github/workflows/ci.yml` the ten `.github/skills/speckit-*/SKILL.md`, `.specify/integrations/copilot.manifest.json`, `ai: claude` in `.specify/init-options.json`, `copilot` in `.specify/integration.json` and the tracked `.vscode/settings.json`
- [x] T009 [US1] Run quickstart.md step 2 locally with a real `factory init` and record the result in the pull request

## Phase 4: User Story 2 – Existing products get the Copilot integration through product sync (P1)

**Independent test**: generator product-sync tests with Copilot paths.

- [x] T010 [P] [US2] Cover `.github/skills/speckit-*` in product sync (replace, compare, a linked `.github/skills` refused, a git-ignored file left alone, `.github/skills/af-*` untouched; FR-008: `.vscode/settings.json` is no Spec Kit path) in `generator/tests/test_product_sync.py` and `generator/tests/helpers.py`
- [x] T011 [P] [US2] Cover the Copilot Spec Kit paths in the exemption (`.github/skills/speckit-plan/SKILL.md` exempt, `.github/skills/af-pr/SKILL.md` and `.github/workflows/ci.yml` not) in `scripts/tests/test_sync_exemption.py`

## Phase 5: User Story 3 – Core's own process and its drift check (P2)

**Independent test**: quickstart.md step 1.

- [x] T012 [US3] Reinstall core's Spec Kit at the pin (research.md R7): fresh install with `install_speckit` into a temporary directory, `apply` onto core, `.specify/init-options.json` from the fresh install; commit `.specify/`, `.claude/skills/speckit-*`, `.github/skills/speckit-*`
- [x] T013 [P] [US3] Add core's own `.vscode/settings.json` and `!.vscode/settings.json` in `.gitignore`
- [x] T014 [US3] Run `python3 scripts/ci/check_speckit_drift.py` online and the one-byte edit of quickstart.md step 1

## Phase 6: Polish & cross-cutting

- [x] T015 [P] Update the Spec Kit lines of `docs/tech.md` (stack table rows, the extension reinstall with the `integration use` round trip, product sync's Spec Kit paths, bundles note) and `docs/structure.md` (tree: `.github/skills/speckit-*`, `.vscode/settings.json`; the ownership table)
- [x] T016 [P] Set US-43 `in-progress` in `docs/roadmap.md`
- [x] T018 [P] Name `.github/skills/speckit-*` in `AGENTS.md` and `stacks/common/agents-block.md`; update `docs/runbooks/self-install-recovery.md` and the risk row of `docs/architecture.md` (review round 1)
- [x] T017 Run the checks of `AGENTS.md` (unit tests, generator tests, `factory_sync.py --check`, doc IDs, sources, spec artefacts, the init smoke steps locally)

## Dependencies

- T001 → T002 → T006; T003, T004, T005 after T001, parallel to each other.
- US1 (T007–T009) after T002; US2 (T010–T011) after T003–T004; US3 (T012–T014) after T001,
  T002, T005.
- Polish after all stories.

## Parallel examples

- T003, T004, T005 (three files).
- T007, T010, T011, T013 (independent files).

## Implementation strategy

MVP is US1 on top of Phases 1–2; US2 and US3 follow in the same pull request, since a product
sync and core's drift check must pass before the change merges.
