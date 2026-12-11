---

description: "Tasks of #642: blue primary and exception-only status tints"
---

# Tasks: Blue primary and exception-only status tints in the organisation tokens

**Input**: Design documents from `specs/642-blue-primary-colour-budget/`

**Prerequisites**: plan.md, spec.md, research.md, data-model.md, contracts/catalogue-parts.md, quickstart.md

**Tests**: requested by the spec (FR-007, FR-008, FR-011): token pairs, badge and icon unit tests, `statusTone`
tests, axe and visual baselines.

**Organization**: by user story; paths from plan.md.

## Format: `[ID] [P?] [Story] Description`

## Phase 1: Setup

- [X] T001 Create a scratch `react` product from this branch with `uv run generator/factory_init.py --product smoke --stack react --skip-speckit <scratch>/react` and `npm ci` in its `web/`, for `npm run tokens`, the token tests and the template smoke

---

## Phase 2: Foundational (token values; blocks every story)

- [X] T002 Set the light values of `primary`, `sidebar-primary` and `ring` per data-model.md (Colour tokens) in the frontmatter of design/DESIGN.md
- [X] T003 [P] Set the dark values of `primary`, `primary-foreground` per data-model.md (Colour tokens) in design/tokens/dark.tokens.json
- [X] T004 Copy design/ into the scratch product's `.factory/design/`, run `npm run tokens` there and copy `web/src/styles/tokens.css` to stacks/react/catalogue/styles/tokens.css

**Checkpoint**: tokens.css carries the blue primary in both modes and the light blue ring.

---

## Phase 3: User Story 1 - Exceptions stand out, everything else stays calm (P1)

**Goal**: only destructive and warning carry a tint; the dashboard's tones follow the state map.

**Independent Test**: badge unit tests and `statusTone` tests; the dashboard Graph shows planned items neutral.

- [X] T005 [P] [US1] Add tint pairs (text `foreground` and each exception tone as a dot on the tone at 10 %/16 % over background and card) to the token tests in stacks/react/template/tokens.rules.test.ts
- [X] T006 [US1] Draw `destructive` and `warning` with the tint, 38 % border and foreground text in `StatusBadge` per contracts/catalogue-parts.md in stacks/react/catalogue/blocks/data-table/columns.tsx
- [X] T007 [P] [US1] Write unit tests for the five tones of `StatusBadge` (tint only for exceptions, label always) in stacks/react/catalogue/blocks/data-table/badges.test.tsx and list the file in the data-table item of stacks/react/catalogue/registry.json
- [X] T008 [P] [US1] Remap `statusTone` to the state map (research.md R7) in dashboard/src/domain/dashboard.ts and extend its tests in dashboard/src/domain/dashboard.test.ts
- [X] T009 [P] [US1] Rename the graph legend's warning and neutral entries in dashboard/src/lib/text/en.ts and dashboard/src/lib/text/pl.ts
- [X] T010 [P] [US1] Show the tones as the colour budget uses them in the showcase (`In review` info, an `Awaits decision` warning) in stacks/react/template/src/app/CatalogueShowcase.tsx and make `In review` info in stacks/react/template/src/features/tasks/labels.ts

**Checkpoint**: US1 testable on its own.

---

## Phase 4: User Story 2 - One blue marks where the user is, in both modes (P1)

**Goal**: the blue is a fill only; links and text in the text colour; dark ring grey; navigation unchanged.

**Independent Test**: token pairs; `grep text-primary` in the catalogue finds nothing; dashboard axe in dark mode.

- [X] T011 [P] [US2] Add the light `ring` on background and card (3:1) and keep `primary-foreground` on `primary` (4.5:1) in the token tests in stacks/react/template/tokens.rules.test.ts
- [X] T012 [US2] Add replacements of `text-primary` as a text colour (button and badge `link` variants, empty and field link hover) to stacks/react/catalogue/postprocess.py and run it, updating stacks/react/catalogue/ui/button.tsx, ui/badge.tsx, ui/empty.tsx and ui/field.tsx
- [X] T013 [P] [US2] Move the dashboard's inline link, the collisions link and the current-step icon to the text colour in dashboard/src/lib/view.tsx, dashboard/src/features/overview/OverviewPage.tsx and dashboard/src/features/branch/BranchPage.tsx

**Checkpoint**: US1 and US2 together are the visible change.

---

## Phase 5: User Story 3 - Grey type icons and priority badges (P2)

**Goal**: `PriorityBadge` and `TypeIcon` in the data-table block.

**Independent Test**: their unit tests and the showcase in both modes with axe.

- [X] T014 [US3] Add `PriorityBadge` and `TypeIcon` per contracts/catalogue-parts.md and data-model.md (Priorities, Issue types) in stacks/react/catalogue/blocks/data-table/columns.tsx and export them with their types from stacks/react/catalogue/blocks/data-table/index.ts
- [X] T015 [P] [US3] Write unit tests for `PriorityBadge` (P0/P1 tinted without dot, P2/P3 outline) and `TypeIcon` (four distinct named icons, muted colour) in stacks/react/catalogue/blocks/data-table/badges.test.tsx
- [X] T016 [US3] Show every priority and every type icon in the "Status and feedback" section of stacks/react/template/src/app/CatalogueShowcase.tsx
- [X] T017 [P] [US3] Name the new parts in the data-table item's description in stacks/react/catalogue/registry.json

---

## Phase 6: User Story 4 - A product knows what the sync changes (P2)

**Goal**: the decision and the design document are current; the pull request says what a product does.

- [X] T018 [US4] Write ADR-0113 (proposed, number from the coordinator) refining ADR-0032 in docs/adr/ and add its row at the end of the index in docs/adr/README.md
- [X] T019 [P] [US4] Describe the blue primary, the colour budget and the dark grey ring in the Colors section and refine rule E10 in design/DESIGN.md
- [X] T020 [P] [US4] Describe the new token pairs and the colour budget in docs/tech.md (UI catalogue and organisation tokens); design/UX.md stays as it is, since UX-TABLE-04 already names `StatusBadge` and rule E10 of design/DESIGN.md names the new parts
- [X] T021 [P] [US4] Flip T-99 to `done` in docs/roadmap.md

---

## Phase 7: Polish & cross-cutting

- [X] T022 Run `uv run generator/stack_smoke.py --stack react <scratch>/react` (template smoke: lint, token check, unit, build) with the branch's catalogue
- [X] T023 Retake the catalogue showcase and template baselines in the pinned container (`npm run e2e:update` in the scratch product's web/, into stacks/react/template/e2e/__screenshots__/), review the diffs; `tasks.spec.ts` › restored view (light, dark) times out under emulation on this Apple-silicon host in three runs and passes natively, so its two images come from CI with `npm run e2e:accept` after the push (`docs/runbooks/visual-baselines.md`)
- [X] T024 Run the dashboard checks (`ci`, lint, typecheck, test, build) and retake its baselines with `npm run e2e:update` in dashboard/, review the diffs, then run `npm run e2e`
- [X] T025 Run the repository checks of AGENTS.md (generator tests, `postprocess.py --check`, `scripts/tests`, `factory_sync --check`, `check_doc_ids`, `check_sources`, `check_spec_artifacts`, `test_design_rules`)
- [X] T026 Grep the change for a company or brand name (SC-005) and for `text-primary` in the catalogue and dashboard

---

## Phase 8: Review round 1 fixes

- [X] T027 Make the routine "Assigned" event neutral in stacks/react/template/src/features/activity/ActivityPage.tsx and "Medium" priority neutral in stacks/react/template/src/features/tasks/labels.ts (R1-2, R1-4)
- [X] T028 Reject `text-primary` and `decoration-primary` in product code and blocks in stacks/react/template/eslint.config.js, with the test "rejects the primary colour on text (E10)" in stacks/react/template/eslint.rules.test.ts named by rule E10 of design/DESIGN.md (R1-3)
- [X] T029 Draw the selected graph node with a `--foreground` border in dashboard/src/features/graph/GraphCanvas.tsx (R1-5); keep the selected toggle segment grey and say so in design/DESIGN.md and ADR-0113 (R1-6, the maintainer)
- [X] T030 Take the template baselines that time out under emulation (`tasks.spec.ts`: restored view, filter menu open dark, after delete, Polish table) from CI with `npm run e2e:accept -- <run id>` after the push (R2-1)

---

## Dependencies & Execution Order

- Setup (T001) → Foundational (T002–T004) → stories.
- US1 and US2 are independent after T004; US3 depends on T006 (shares `columns.tsx` and the tint classes).
- US4 needs the ADR number from the coordinator; T019–T021 are independent.
- Polish after all stories: T022 before T023 (smoke installs the product), T024 independent of T022/T023.

## Parallel Example: User Story 1

```text
T005 tokens.rules.test.ts | T007 badges.test.tsx | T008 dashboard.ts | T009 en.ts, pl.ts | T010 showcase, labels.ts
```

## Implementation Strategy

MVP: Phase 2 + US1 + US2 (the visible colour budget). Then US3 (parts for the next items) and US4 (records), then
the baselines once, at the end, since every visual change lands before them.
