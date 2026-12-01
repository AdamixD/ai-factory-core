# Tasks: UI review and quality gates – the `ui` axis, visual baselines and protected end-to-end checks

**Input**: [spec.md](spec.md), [plan.md](plan.md), [research.md](research.md)

**Tests**: included where the plan names them (generator, CI check, pin consistency, lint rules,
end-to-end baselines); the skills are tested by evals.

## Phase 1: Setup

- [x] T001 After #63 merges into `develop`: rebase `feat/61-ui-review-gates`, check that ADR-0037 and FR-24 are still the next free IDs (renumber otherwise), and read #63's merged `design/UX.md`, E1–E10, `e2e/` specs and reference application (plan, Order)

## Phase 2: File class `ui` (US1, US6)

- [x] T002 `generator/factory/policies.py` and `generator/factory/profile.py`: class `ui`, accepted in a stack only with `ui: true`; profile key `file-classes:` accepted only for `kind: core`; `stacks/react/stack.yaml` declares `ui` (`src/**`, `e2e/**`, `index.html`, `playwright.config.ts`) (FR-001, plan decision 1)
- [x] T003 Core profile `.factory/factory.yaml` declares class `ui` for the catalogue, the template's UI files and `design/`; regenerate `.factory/file-classes.json` with `factory sync` (FR-001)
- [x] T004 [P] Generator tests: class `ui` in a `react` product's `.factory/file-classes.json`, empty without a UI stack, refused in a stack without `ui: true`, core key refused for products, core globs published (FR-001)

## Phase 3: Template – helper, configuration, scripts (US3, US4)

- [x] T005 `stacks/react/template/e2e/state.ts`: extended `test` (fixed clock, failure on page errors), `expect`, `checkState(page, state)` (fonts and finite animations settled, axe WCAG 2.1 A/AA, `toHaveScreenshot` full page, `AF_SCREENSHOTS` copy); keep #63's `springSettle` export and the focus-guard exclusion; remove `e2e/axe.ts`; move every spec to `./state` with unique state names (FR-006, plan decision 2)
- [x] T006 `stacks/react/template/playwright.config.ts`: `snapshotPathTemplate`, `ignoreSnapshots` unless `AF_BASELINES`, `updateSnapshots: "none"`, `maxDiffPixels: 0` (FR-006, plan decision 3)
- [x] T007 `stacks/react/template/scripts/baselines.mjs` (`accept <run-id> [--into <dir>]` through `gh run download`; `update` through `docker run` with the pinned digest, `--ipc=host`, a named volume for `node_modules`, a clear stop without `docker`) and `scripts/e2e-shots.mjs`; `package.json` scripts `e2e:accept`, `e2e:update`, `e2e:shots` (FR-006, FR-003, plan decision 4)
- [x] T008 `stacks/react/template/eslint.config.js` + `eslint.rules.test.ts`: e2e rules (value imports of `@playwright/test` and `@axe-core/playwright` only in `state.ts`, `import type` allowed; `.skip`, `.only`, `.fail`, `toHaveScreenshot`, `page.screenshot` forbidden; `test.fixme` needs a core issue link) with a seeded violation each (FR-008, US4, plan decision 6)
- [x] T009 [P] Anti-slop rules in `eslint.config.js` + `eslint.rules.test.ts`: gradients and `bg-clip-text`, `animate-*`, `transition-all` (also in the catalogue), one-sided borders wider than 1 px, `tracking-*`, `leading-*`, `text-justify`, `clip-path` utilities, `Card` in `Card`; each fails in a feature and is silent in the catalogue, blocks and reference application (FR-009, US5, plan decision 7)

## Phase 4: Protection and CI (US3, US4, US6)

- [x] T010 `scripts/ci/check_catalogue_changes.py` + `scripts/tests/test_check_catalogue_changes.py`: protect `web/e2e/state.ts`, `web/playwright.config.ts`, `web/scripts/baselines.mjs`, `web/scripts/e2e-shots.mjs`, `web/e2e/__screenshots__/catalogue.spec.ts/`; expected npm scripts (FR-008, plan decision 6)
- [x] T011 `stacks/react/managed/ci.yml`: job `Web` in the container by digest with `--ipc=host` and `AF_BASELINES=1`; on failure re-run with `--update-snapshots=changed` and upload artefacts `baselines` and `e2e-results` (FR-007, plan decision 5)
- [x] T012 Core `.github/workflows/ci.yml`: `Template smoke` in the same container with the same artefacts; `Init smoke` asserts class `ui` in the `react` product (FR-007, FR-001)
- [x] T013 [P] `scripts/tests/test_playwright_pins.py`: the image digest agrees in `baselines.mjs`, the product workflow and core CI, and the tag matches `@playwright/test` in the template's `package.json` and lockfile (plan decision 4)
- [x] T014 Baselines: get a CI run in the container (pushing the branch only with the maintainer's yes; or `e2e:update` where a container runtime exists); accept the `baselines` artefact into `stacks/react/template/e2e/__screenshots__/`; three CI runs on unchanged code with zero differences (SC-003, SC-006)

## Phase 5: Review (US1, US2, US7, US8)

- [x] T015 `skills/af-code-review/references/web-interface-guidelines.md` (upstream `command.md` at `434b7f9`, unchanged), `LICENSE-web-interface-guidelines.txt` (MIT), `ui-patterns.md` (adapted Impeccable anti-patterns and rubric questions, header with commit and changes), `LICENSE-impeccable.txt` (Apache-2.0); a core test checks the guidelines' SHA-256 (FR-005, US7, plan decision 9)
- [x] T016 `skills/af-code-review/references/axis-ui.md`: six sections with severities, inputs, what not to repeat from CI (FR-004, plan decision 9)
- [x] T016a Rename the label `review (#61)` to `review (ui)` in `design/UX.md`, `design/DESIGN.md` (legend and E rules) and `scripts/tests/test_design_rules.py`; `axis-ui.md` lists the rules with that label as the reviewer's (plan decision 6, spec Clarifications "rebase on #63")
- [x] T017 `skills/af-code-review/SKILL.md`: axis `ui` by class, no "UI review" line, step "Screenshots" (product and core), inputs of axis `ui`, verbatim overrides; `references/review-record.md` without the UI line; `references/axis-standards.md` language exception (FR-002, FR-003, FR-010, plan decisions 8 and 10)
- [x] T018 [P] `agents/af-reviewer.md` (axis `ui`, screenshots as images) and `skills/af-pr/SKILL.md` (verbatim overrides) (FR-004, FR-010, plan decision 10)
- [x] T019 [P] `skills/af-ui/SKILL.md`: `checkState` for every acceptance state, baseline commands, visual changes with updated baselines (FR-011, plan decision 11)
- [x] T020 Evals in `skills/af-code-review/evals/` (`evals.json`, `fixture.py`): UI branch with a broken `UX-…` rule, a wrong block and two primary actions; backend-only branch; Polish override reason; run by hand, results in `specs/061-ui-review-gates/evals-results.md` (SC-001, SC-002, US8)

## Phase 6: Decisions and docs

- [x] T021 ADR-0037 (proposed, `supersedes: ADR-0015` on acceptance) and its row in `docs/adr/README.md`; FR-24 (proposed) in `docs/requirements/requirements.md` (FR-012, plan decision 12)
- [x] T022 `docs/tech.md` (axis `ui`, pins: image digest, Vercel and Impeccable commits and hashes; replace the "UI review: not run" text), `docs/structure.md` (`e2e/state.ts`, `e2e/__screenshots__/`), `AGENTS.md` (one bullet), stack `react` sections, `docs/runbooks/visual-baselines.md` (FR-012)

## Phase 7: Verify and deliver

- [x] T023 Run every check in `AGENTS.md`, Init smoke and Template smoke locally (comparison skipped on macOS; CI compares); fix failures (SC-007)
- [ ] T024 Review with `af-code-review` including axis `ui` on screenshots (record in `specs/061-ui-review-gates/review.md`); then `af-pr`; push, open and merge only with the maintainer's yes, merge through `af-merge`

## CI record (T014, SC-003, SC-006)

All runs on `feat/61-ui-review-gates` through `workflow_dispatch`, job `Template smoke` in the
pinned container (`https://github.com/AdamixD/ai-factory-core/actions/runs/<id>`):

- Missing baselines fail and new ones are uploaded (US3 AS5, US6 AS2): 46653693004 (all states,
  artefact `baselines`, accepted in `0fea276`); 46708826238 (three new result states).
- A changed screen fails with expected, actual and difference images (US3 AS2): 46657716106,
  46667931498, 46673690809 (artefact `e2e-results`); they also found the unstable states fixed
  in this branch and the data-table defect.
- Control series on unchanged code (SC-006): 46682530955 green at `e51b2d6`; at `6bdd4d5`
  46727136251, 46727151894, 46727166995 and 46727195394 green, 46727180505 failed on about 200
  pixels of a blurred popup shadow (rendering noise, invisible), after which the per-capture
  limit was raised from 25 to 250 pixels. The final series runs on the pull request's commit.

## Dependencies

T001 → Phase 2 → Phase 3 (T009 in parallel with T005–T008) → Phase 4 (T014 needs T005–T012) →
Phase 5 (T015–T019 in parallel by file; T020 needs T017) → Phase 6 → Phase 7.
