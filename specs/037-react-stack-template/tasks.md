# Tasks: Stack `react`, per-stack docs sections and the template smoke

**Input**: `specs/037-react-stack-template/spec.md`, `plan.md`, `research.md`.

## Phase 1: Setup

- [x] T001 Create issue #37 and branch `feat/37-react-stack-template` (core extension script)
- [x] T002 Record the maintainer's decisions (spec, Clarifications) and the pins (research.md)

## Phase 2: Generator – stack contract, sections, `ui` check (US1, US2)

- [x] T003 [US1] `generator/factory/profile.py`: `stack_options()` with `directory`, `ui` (bool, default false), `managed` (`{from, to}` list), `smoke` (list of strings), validated (FR-001, FR-008)
- [x] T004 [US1] [US2] `generator/factory/init.py`: `ui` check, per-stack managed files through `Plan.add`, sections appended to the common `docs/tech.md` and `docs/structure.md` in profile order, missing fragment = error (FR-007, FR-008)
- [x] T005 [P] [US4] `generator/factory/smoke.py` + `generator/stack_smoke.py` (PEP 723 CLI, exit 0/1/64) (FR-009)
- [x] T006 [US1] [US2] [US4] `generator/tests/test_init.py` and `test_smoke.py`: US1 scenarios 1 and 4, US2 scenarios 1–3, US4 scenario 2 (stack managed path colliding with a common one), smoke runner order and stop at first failure (FR-011)

## Phase 3: Common layer and design source (US2)

- [x] T007 [P] [US2] `stacks/common/template/docs/tech.md` and `docs/structure.md` (common part); product `AGENTS.md` read-first line (FR-007)
- [x] T008 [P] [US1] `design/DESIGN.md` (shadcn colour names, lint clean with `designmd lint`) (FR-006)

## Phase 4: Stack package `react` (US1, US3)

- [x] T009 [US1] `stacks/react/stack.yaml`, `sections/tech.md`, `sections/structure.md`, `managed/ci.yml` (FR-001, FR-007)
- [x] T010 [US1] Template project files: `package.json` (exact pins, scripts), `.npmrc`, `.nvmrc`, `index.html`, Vite, Vitest, Playwright and TypeScript configs, `components.json`; `npm install` to produce `package-lock.json` (FR-002)
- [x] T011 [US1] Styles and UI kit: `src/styles/tokens.css` (exported), `globals.css`, shadcn `button`, `input`, `label`, `card` via `shadcn@4.23.1` (with its `cn` package) (FR-002, FR-006)
- [x] T012 [US1] Reference slice `tasks`: `src/domain/task.ts`, `src/api/tasks.ts`, `src/mocks/` (handlers, browser, node, `public/mockServiceWorker.js`), `src/features/tasks/`, `src/app/App.tsx`, `src/main.tsx`; unit test and `e2e/tasks.spec.ts` with axe (FR-003, FR-004)
- [x] T013 [US3] `eslint.config.js` (import-x zones, no-cycle, better-tailwindcss, `no-restricted-syntax`), `scripts/check-tokens.mjs`, `scripts/check-licenses.mjs`, `eslint.rules.test.ts` (each rule fires on a snippet) (FR-005, FR-005a)

## Phase 5: CI (US4)

- [x] T014 [US4] `.github/workflows/ci.yml`: job `Template smoke` (setup-node from `.nvmrc`, init `--ui web --stack react --skip-speckit`, `stack_smoke.py`) (FR-010)
- [x] T015 [US4] Local template smoke: init into a temporary directory, run `stack_smoke.py`; time it (SC-001); break one rule on purpose and see lint fail (SC-002)

## Phase 6: Documentation and decisions

- [x] T016 [P] ADR-0024 (proposed) + index row; FR-13 in the register (FR-012)
- [x] T017 [P] Core `docs/tech.md` (stack row, pins, template smoke, licence gate), `docs/structure.md` (`design/`, `stacks/react/`, `stack_smoke.py`), `AGENTS.md` checks (FR-012)
- [x] T018 Run sync (`--check`) and every check in `AGENTS.md`; mark tasks done (SC-003, SC-004)

## Dependencies

T003 → T004 → T006; T005 independent; T007, T008 before T009; T009 → T010 → T011 → T012 → T013 → T015; T014 after T005 and T009; T016–T018 last.
