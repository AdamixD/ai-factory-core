# Tasks: Design system catalogue v1 – Operate blocks, routing and the UX standard

**Input**: [spec.md](spec.md), [plan.md](plan.md), [research.md](research.md)

**Tests**: included where the plan names them (generator, CI check, template scripts, lint rules,
blocks, e2e, design rules); the skill is tested by evals.

## Phase 1: Setup

- [x] T001 Pin `@tanstack/react-table` 9.3.1, `@tanstack/react-router` 1.170.46, `motion` 14.14.0, `react-hook-form` 7.92.0, `@hookform/resolvers` 7.0.10 in `stacks/react/template/package.json` and regenerate `package-lock.json` in a product made by init; licence gate passes (FR-012)
- [x] T002 Author the 19 new components with shadcn CLI 4.23.1 (`base-rhea`, lucide) in a scratch product; copy into `stacks/react/catalogue/ui/`; extend `stacks/react/catalogue/postprocess.py` (move `use-mobile` into `ui/`, rewrite its import, drop the unused `React` import, motion tokens in the new files) and the README's `add` list (FR-001, research R1)
- [x] T003 Add the 19 items to `stacks/react/catalogue/registry.json` with descriptions, dependencies and registry dependencies (FR-001)

## Phase 2: Foundation (blocks every user story)

- [ ] T004 `generator/factory/catalogue.py`: item type `registry:block` with required targets under `src/components/blocks/`, `OWNED` gains the directory, the index gains a "Blocks" table (plan decision 1)
- [ ] T005 [P] Generator tests in `generator/tests/test_catalogue.py` (block targets, owned directory, index, lock, collision with a template file, target outside the owned directories) (plan decision 1)
- [ ] T006 [P] Protect `web/src/components/blocks/` in `stacks/react/template/scripts/check-catalogue.mjs` (+ `catalogue.rules.test.ts`) and `scripts/ci/check_catalogue_changes.py` (+ `scripts/tests/test_check_catalogue_changes.py`) (US1 AS2)
- [x] T007 Spring tokens in `design/tokens/motion.tokens.json`; `stacks/react/template/scripts/tokens.mjs` writes `src/styles/motion.ts` and the `linear()` spring easings in `tokens.css` (`--check` covers both); `tokens.rules.test.ts` compares the samples with `motion`'s spring; regenerate `stacks/react/catalogue/styles/tokens.css` and add `styles/motion.ts` to the catalogue (plan decision 6)
- [ ] T008 Lint in `stacks/react/template/eslint.config.js` + `eslint.rules.test.ts`: table, form and router libraries confined (router only in `src/app/routes.tsx`), the `motion` component banned everywhere, `shadow-*` classes only in the catalogue, the blocks directory scoped like the catalogue; a positive and a negative case each (plan decisions 2, 6, 9)
- [ ] T009 `stacks/react/template/scripts/check-bundle.mjs` (motion chunk ≤ 55 kB gzip, no `motion` component) run by the `build` script; `vite.config.ts` names the motion chunk; `stack.yaml` manages `design/UX.md` → `.factory/design/UX.md` (plan decisions 6, 8)

## Phase 3: User Story 1 – blocks for Operate screens (P1)

- [x] T010 [US1] Motion patches in `stacks/react/catalogue/patches/` for `dialog.tsx`, `alert-dialog.tsx`, `sheet.tsx` (keep-mounted portal, `AnimatePresence`, `m` popups on the spring, centred without transforms), applied by `postprocess.py`; toast and sidebar easings switched to the spring easing (plan decision 6)
- [ ] T011 [US1] Blocks `i18n` (`en.ts`, `pl.ts`, `LocaleProvider`, `useMessages`, `useFormat`) and `motion-provider.tsx`, with a key-parity unit test (FR-007, US9)
- [ ] T012 [US1] Blocks `states.tsx` (empty, no results, loading, error with retry, not found, route pending and error) and `page.tsx` (page header, two-column section layout, page container) (FR-002)
- [ ] T013 [US1] Block `navigation.tsx` (typed `Link`, `useTableUrlState`, route title and breadcrumbs from matches, `useBlocker` adapter) and `app-shell.tsx` (variant inset: navigation groups with counters, context switcher, account menu, header with trigger, breadcrumbs, actions slot, mode toggle; `document.title`; page change motion) (FR-002, FR-005)
- [ ] T014 [US1] Block `confirm-dialog.tsx` (title with verb and count, consequences, confirm repeats the verb, destructive, pending) (FR-002)
- [ ] T015 [US1] Add the blocks to `registry.json` as `registry:block` items and the catalogue showcase (`src/app/CatalogueShowcase.tsx`) with every new component and block state (FR-002, FR-010)

## Phase 4: User Story 2 – data table (P1)

- [ ] T016 [US2] Block `data-table/` (`data-table.tsx`, `toolbar.tsx`, `faceted-filter.tsx`, `view-options.tsx`, `pagination.tsx`, `bulk-actions.tsx`, `columns.tsx` helpers for selection, number, date, status and row actions, `search.ts` with `tableSearch()`): client and server mode, URL state with defaults and fallbacks, row presence and layout motion, development warning above 1,000 rows (FR-003)
- [ ] T017 [US2] Vitest for the data table: search schema defaults and fallbacks, client filtering, sorting and paging, server mode calls `fetchPage` with the state, selection and bulk actions, status label required (FR-003, SC-004)

## Phase 5: User Story 3 – forms and settings (P1)

- [ ] T018 [US3] Block `form-page.tsx` (react-hook-form with the Zod resolver; error summary with links and focus; inline errors; `noValidate`; pending submit; API field errors; unsaved-changes guard through the adapter and `beforeunload`; sticky action footer) and form field components; `settings-page.tsx` (save enabled when dirty, toast on success) (FR-004)
- [ ] T019 [US3] Vitest for the form page and settings: summary and focus, API errors kept with values, pending prevents double submit, dirty rule, optional marker (FR-004)

## Phase 6: User Story 7 – routing and the reference application (P2)

- [ ] T020 [US7] Template `src/app/routes.tsx` (code routes, `validateSearch`, `staticData.title`, default pending, error and not-found views, browser history, `Register`) and `src/app/App.tsx` (`AppRouter`, locale, providers); remove the hash routing (FR-005)
- [ ] T021 [US1] Reference application: domain `Task` extended, API client and mock handlers (list, paginated list, create, bulk update and delete, settings), 120 mock tasks; features `tasks` (data table client mode, selection with bulk complete and delete), `tasks` form page (`/tasks/new`), `activity` (server mode), `settings`; feature tests (FR-010)
- [ ] T022 [US1] E2E in `stacks/react/template/e2e/`: one spec per page and the showcase, every state scanned with axe in both projects; URL round-trips in client and server mode (search text with reserved characters); the data table with locale `pl`; error summary and focus; unsaved-changes guard; not found; keyboard focus pass; tabular figures; reduced motion (no transform on dialog, sheet, rows) (FR-010, US9, SC-002, SC-004, SC-005)

## Phase 7: User Stories 4 and 5 – the UX standard and E1–E10 (P2)

- [ ] T023 [US4] Write `design/UX.md` (frontmatter, attribution, rules by area with Rule, Source, Implemented by, Checked by; GOV.UK with OGL v3 attribution, Carbon paraphrased with links) (FR-008)
- [ ] T024 [US5] Add "Aesthetic rules" E1–E10 with "Checked by" to the prose of `design/DESIGN.md`; `designmd lint` stays clean (FR-009)
- [ ] T025 [US4] `scripts/tests/test_design_rules.py`: parse `UX.md` and E1–E10; unique IDs, four fields, a source per rule, every named lint rule and test exists in the template (FR-008, FR-009, SC-003)

## Phase 8: User Story 8 – agents (P2)

- [ ] T026 [US8] Update `skills/af-ui/SKILL.md` (blocks and `UX.md` first, routes in `routes.tsx`, URL state, dictionaries) and `skills/af-ui/evals/evals.json` (list with filters, create form, settings section, missing date picker; Polish and English); run them in a product made by init and record results in `specs/063-design-system-catalogue/evals-results.md` (FR-011, SC-007)

## Phase 9: Polish and cross-cutting

- [ ] T027 Write ADR-0035 and ADR-0036 (proposed), add their rows to `docs/adr/README.md`, add FR-23 (proposed) to `docs/requirements/requirements.md` (FR-013)
- [ ] T028 Update `docs/tech.md` (pins with version, commit, date; blocks; routing; motion and springs; dictionaries; UX standard), `docs/structure.md`, `AGENTS.md`, `stacks/react/catalogue/README.md` (patches, blocks), `stacks/react/sections/tech.md` and `structure.md` (FR-012, FR-013)
- [ ] T029 Core CI `Init smoke` in `.github/workflows/ci.yml`: assert the blocks directory, the index's blocks table and `.factory/design/UX.md` in the `react` product (US1 AS1, US4 AS1)
- [ ] T030 Run every check in `AGENTS.md`, Init smoke and Template smoke locally; fix failures (SC-008)
- [ ] T031 Review with `af-code-review` (record in `specs/063-design-system-catalogue/review.md`); rebase on `develop` after #65 merges and re-check IDs; then `af-pr`; push, open and merge only with the maintainer's yes, merge through `af-merge`

## Dependencies

Phase 1 → Phase 2 → T010–T015 → Phases 4 and 5 (T016–T019 in parallel by file) → Phase 6
(T020 needs T013; T021 needs T016 and T018; T022 needs T021) → Phase 7 (T025 needs T022 and
T023/T024) → Phase 8 (needs a product made after T021) → Phase 9.
