# Tasks: Design system foundation – Base UI catalogue, organisation tokens and managed distribution

**Input**: [spec.md](spec.md), [plan.md](plan.md), [research.md](research.md)

**Tests**: included where the plan names them (generator, CI check, template scripts, lint rules,
e2e); the skill is tested by evals.

## Phase 1: Spike – the maintainer chooses style and font (US3, blocks Phases 3–5)

- [X] T001 [US3] Build the spike screen (page header, data table with numeric columns and tabular figures, row actions menu, status badges; form in a card with field, input, select, checkbox, textarea and a validation error; an open dialog; a toast) in three scratch products outside the repository: shadcn `mira` and `rhea` on Base UI (CLI 4.23.1) and coss ui (its registry, Base UI) (FR-008, plan Phase A)
- [X] T002 [US3] Capture 12 screenshots (3 variants × Inter/Geist × light/dark, 1440×900, PNG < 1 MB) with Playwright into `specs/062-design-system-foundation/spike/` and publish a review page with them side by side (FR-008)
- [X] T003 [US3] Record the maintainer's choice of style and font and the reason in the spec's Clarifications; discard the other variants (FR-008, SC-004)

## Phase 2: Foundation (blocks the remaining user stories)

- [X] T004 Author the catalogue v0 with the pinned CLI in the chosen style (`iconLibrary: lucide`) and copy it into `stacks/react/catalogue/ui/`; write `stacks/react/catalogue/registry.json` (items, descriptions, dependencies, files), the shadcn/ui MIT notice and `stacks/react/catalogue/README.md` (authoring and upgrade procedure); replace the components' literal animation durations and easings with the motion token classes (FR-001, FR-007, plan Phase B)
- [X] T005 Write `design/DESIGN.md` v1 (OKLCH light values with shadcn semantic names incl. `chart-*` and `sidebar-*`, typography scale with base 13 (spike decision), radius, spacing, prose) and the DTCG sidecars `design/tokens/dark.tokens.json` and `design/tokens/motion.tokens.json`, values tuned to the chosen variant (FR-005)
- [X] T006 Read `catalogue:` in `generator/factory/profile.py` (`stack_options`: path exists, manifest parses, files exist, names unique) and add it to `stacks/react/stack.yaml` (plan decision 1)
- [X] T007 Materialise the catalogue in `generator/factory/init.py`: item files with modes, the index `web/src/components/ui/README.md`, the lock `.factory/ui.lock.json`; remove `src/components/ui/` from the template (FR-002, FR-006, plan decision 2)
- [X] T008 [P] Generator tests in `generator/tests/test_catalogue.py` (planned in `test_init.py`) (files and modes, index, lock, collision with a template file, missing catalogue file, invalid manifest; no catalogue for `--ui none`) and `generator/tests/test_sync.py` if validation is shared (FR-002)

## Phase 3: User Story 1 – the catalogue is protected in products (P1)

- [X] T009 [US1] Write `stacks/react/template/scripts/check-catalogue.mjs` and `catalogue.rules.test.ts` (unchanged passes; edit, delete, add fail with the file named) and add it to `npm run lint` (FR-003)
- [X] T010 [P] [US1] Write `scripts/ci/check_catalogue_changes.py` and `scripts/tests/test_check_catalogue_changes.py` (unchanged passes; catalogue file change fails; lock-only change fails; `sync/` head passes; a release from `develop` into `main` skipped, a hotfix into `main` checked) (FR-003, plan decision 3)
- [X] T011 [US1] Add the check to `stacks/react/stack.yaml` `managed:` and a job `Catalogue` to `stacks/react/managed/ci.yml` (pull requests, `fetch-depth: 0`) (FR-003)

## Phase 4: User Story 2 – product code uses only the catalogue and organisation tokens (P1)

- [X] T012 [US2] Write `stacks/react/template/scripts/tokens.mjs` (write, `--check`, `--dtcg`; `:root`, `.dark`, `@theme inline`, motion variables, reduced-motion block) replacing `check-tokens.mjs`; `tokens.rules.test.ts` (generation, drift, contrast pairs AA in light and dark); manage the sidecars into `.factory/design/tokens/` via `stack.yaml` (FR-005, FR-006, plan decision 4)
- [X] T013 [US2] Update `package.json` and regenerate `package-lock.json` in a product made by init (add `@base-ui/react`, the chosen font package, `yaml`; remove `radix-ui`; `shadcn` not added and the stylesheet moved into the catalogue, see the plan's Implementation notes), `components.json` (`base-<style>`, lucide); allow OFL-1.1 for font packages in `scripts/check-licenses.mjs` (FR-012)
- [X] T014 [US2] Lint rules in `stacks/react/template/eslint.config.js` (restricted imports, raw interactive elements naming the catalogue component; scoped away from `src/components/ui/`) with a positive and a negative case each in `eslint.rules.test.ts` (FR-004, SC-002)

## Phase 5: User Story 4 – dark mode and motion (P2)

- [X] T015 [US4] Add `theme-provider.tsx` and `mode-toggle.tsx` to the catalogue (class `dark`, system default, `sessionStorage`), `TooltipProvider` and `Toaster` in `src/app/`; port the reference slice `tasks` to catalogue components (table, badge, dialog, toast, field) (FR-007, plan decision 6)
- [X] T016 [US4] Playwright: light and dark projects with axe on every page test, one reduced-motion test (no transform animation on dialog and toast open), one mode-toggle test (switch applies, persists after reload in the session) (FR-009, SC-003, US4 AS3)

## Phase 6: User Story 5 – agents build UI from the catalogue (P2)

- [X] T017 [US5] Write `skills/af-ui/SKILL.md` (`metadata.scope: "stack:react"`; catalogue index first, compose, tokens only, never write primitives, icons, tokens or catalogue files, missing component → core request, reference slice, lint and e2e) (FR-010)
- [X] T018 [US5] Write `skills/af-ui/evals/evals.json` (form screen; missing date picker; "make the button pink"; PL and EN), run them by hand and record results in `specs/062-design-system-foundation/evals-results.md` (FR-010, SC-005)

## Phase 7: User Story 6 – tokens ready for design tools (P3)

- [X] T019 [US6] Core CI: `Template smoke` writes `design-tokens.json` with `npm run tokens -- --dtcg` and uploads it as an artefact (actions pinned by SHA) (FR-011)

## Phase 8: Polish and cross-cutting

- [X] T020 Core CI `Init smoke`: assert catalogue files, index and lock in the `react` product and their absence in the `--ui none` product, and the managed sidecars (spec US1 AS1, US2 AS4)
- [X] T021 Write ADR-0031 and ADR-0032 (proposed), add their rows to `docs/adr/README.md`, add FR-20 (proposed) to `docs/requirements/requirements.md` (FR-013)
- [X] T022 Update `docs/tech.md` (pins with version, commit, date; catalogue authoring and upgrade; token pipeline; checks), `docs/structure.md`, `AGENTS.md`, `stacks/react/sections/tech.md` and `structure.md` (FR-012, FR-013)
- [X] T023 Run every check in `AGENTS.md`, Init smoke and Template smoke locally; fix failures (SC-006)
- [ ] T024 Review with `af-code-review` (record in `specs/062-design-system-foundation/review.md`), then `af-pr`; push, open and merge only with the maintainer's yes, merge through `af-merge`

## Added during implementation

- [X] T025 [US4] Catalogue showcase `src/app/CatalogueShowcase.tsx` at `/#catalogue` and `e2e/catalogue.spec.ts` (every component, each state, axe in light and dark) (FR-009, review R1-2)
- [X] T026 [US5] Point the feature layer of `skills/af-prototype/references/build.md` at `af-ui` (FR-010)

## Dependencies

Phase 1 → Phase 2 → Phases 3–7 (T009–T011 and T012–T014 can run in parallel; T015 needs T004
and T012; T016 needs T015; T018 needs a product made after T007) → Phase 8.
