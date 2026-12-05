# Implementation Plan: UI review and quality gates – the `ui` axis, visual baselines and protected end-to-end checks

**Branch**: `feat/61-ui-review-gates` | **Date**: 2026-12-01 | **Spec**: [spec.md](spec.md)

**Input**: Feature specification from `specs/061-ui-review-gates/spec.md`; facts in
[research.md](research.md) (Playwright container pin, Impeccable patterns classified, Vercel
guidelines, where file classes come from, the gates a product can weaken).

## Summary

`af-code-review` gains axis `ui`, selected by a new file class `ui` (stacks with `ui: true`, and
core's own catalogue paths) and run by the generic `af-reviewer` with the checklist
`axis-ui.md`: conformance to the catalogue, the `UX-…` rules and E1–E10, fit to the job per user
story, end-to-end coverage, adopted Impeccable anti-patterns and rubric questions, and Vercel's
guidelines as a pinned reference. The reviewer looks at screenshots of every state the
end-to-end tests scan. The end-to-end state helper becomes one protected file that settles a
state, scans it with axe and compares its screenshot with a Linux baseline rendered in the
Playwright container pinned by digest; CI runs the tests in that container and uploads new
baselines and differences; two npm scripts take baselines from CI or render them locally. Lint
forbids weakening the tests and rejects "AI slop" patterns. ADR-0037 (superseding ADR-0015 on
acceptance) and FR-24 are proposed.

## Technical Context

**Language/Version**: Python 3.11+ (generator, core checks); Node 26 ES modules (stack scripts);
TypeScript 6.0 / React 19.3 (template e2e); Markdown (skills, checklist, ADR, docs)

**Primary Dependencies**: no new npm package; Playwright container image
`mcr.microsoft.com/playwright:v1.65.1-noble@sha256:1507cbfc550a63a6b7396791ca4f00df17beb56342d2447b3f106c306f525579`
(CI and the local script); vendored text: Vercel `web-interface-guidelines` `434b7f9` (MIT),
adapted Impeccable `e8bb443` patterns (Apache-2.0)

**Storage**: baselines as PNG files in the repository (`web/e2e/__screenshots__/`, in core under
`stacks/react/template/e2e/__screenshots__/`)

**Testing**: `unittest` (`generator/tests/`, `scripts/tests/`); Vitest `eslint.rules.test.ts` in
the template; Playwright + axe + screenshot comparison in the container (Template smoke, product
workflow); `af-code-review` evals by hand, results in `evals-results.md`

**Target Platform**: macOS (developers, no container runtime required) and Linux; GitHub Actions
`ubuntu-latest` with `container:`

**Project Type**: process tooling and a stack template

**Performance Goals**: Template smoke grows by the image pull (cached by the runner when possible)
and the screenshot comparisons; three repeated runs produce zero differences (SC-006)

**Constraints**: rebase on `develop` after #63 merges, before implementation; one distribution
channel (ADR-0021); skills tool-neutral (ADR-0008); no Impeccable at runtime; CI never commits

**Scale/Scope**: 1 file class, 1 profile key for core, 1 checklist + 3 reference files, 2 skill
updates + 1 agent update, 1 e2e helper, 2 stack scripts, lint rules (~6 e2e, ~8 anti-slop), 2
workflows, the protected-paths check, baselines for the reference application and the showcase
(about 40 states × 2 modes), 1 ADR, 1 FR, docs and a runbook

## Constitution Check

| Principle | Status |
|---|---|
| I. Spec-driven, built with itself | Pass – full path; this feature's own review runs axis `ui` (US6) |
| II. Specs are history, `docs/` is living state | Pass – `docs/tech.md`, `docs/structure.md`, stack sections and a runbook updated; spec 057 and 063 unchanged |
| III. Stable identifiers | Pass – ADR-0037 and FR-24 after #63's ADR-0035/0036 and FR-23 (renumbered on rebase if `develop` moved) |
| IV. No fork of Spec Kit | Pass |
| V. One source, two agents | Pass – checklist and references are Markdown in `af-code-review`; a tool without image input reviews code only and says so |
| VI. Guardrails are checks | Pass – helper, configuration and scripts protected by the `Catalogue` job; lint rules with seeded tests; baselines compared in CI |
| VII. Decisions are recorded | Pass – ADR-0037 supersedes ADR-0015 on acceptance |
| VIII. English, attributed, reviewable | Pass – the override reason in the maintainer's language is a recorded language exception (ADR-0037, like ADR-0023); MIT and Apache-2.0 texts included |

Re-checked after design: no change.

## Decisions taken in planning (for the maintainer's approval)

1. **File class `ui`.** `FILE_CLASSES` gains `ui`; a stack may declare it only with `ui: true`.
   Stack `react`: `src/**`, `e2e/**`, `index.html`, `playwright.config.ts`. Core declares its own
   classes with a new profile key `file-classes:` in `.factory/factory.yaml`, allowed only for
   `kind: core` (globs from the repository root): `ui` = `stacks/react/catalogue/**`,
   `stacks/react/template/src/**`, `stacks/react/template/e2e/**`,
   `stacks/react/template/index.html`, `design/**`. `factory sync` writes both into
   `.factory/file-classes.json`.
2. **One state helper.** `web/e2e/axe.ts` becomes `web/e2e/state.ts`: it exports `test` (Playwright
   `test` extended with a fixed clock, `page.clock.setFixedTime("2026-01-15T09:00:00Z")`, and a
   failure on page errors), `expect`, and `checkState(page, state)`: wait for fonts and finite
   animations, scan with axe (WCAG 2.1 A/AA, unchanged), compare `toHaveScreenshot(<state>.png,
   { fullPage: true, animations: "disabled" })`, and, when `AF_SCREENSHOTS` names a directory, save
   the screenshot there for the reviewer (`<dir>/<project>/<spec>/<state>.png`). `state` is
   required and unique per test file. #63's specs are moved to it on rebase; `state.ts` keeps
   #63's `springSettle` export (used by `motion.spec.ts`) and its axe exclusion of Base UI's focus
   guards (`[data-base-ui-focus-guard]`).
3. **Playwright configuration.** `snapshotPathTemplate:
   "{testDir}/__screenshots__/{testFilePath}/{arg}-{projectName}{ext}"` (no platform: baselines
   are Linux only); `ignoreSnapshots: !process.env.AF_BASELINES` (only the container sets it);
   `updateSnapshots: "none"`; default `threshold` 0.2 with `maxDiffPixels: 0`.
4. **Container and scripts.** The image digest lives in `web/scripts/baselines.mjs`, the product
   workflow and core CI; a core test checks the three agree and match the `@playwright/test` pin.
   `npm run e2e:accept -- <run-id>` downloads the `baselines` artefact of a CI run with `gh run
   download` and copies the changed images into `e2e/__screenshots__/`; `npm run e2e:update` runs
   the tests in the container (`docker run --ipc=host`, a named volume for Linux `node_modules`,
   `AF_BASELINES=1 … --update-snapshots=changed`) and stops with a message when `docker` is
   missing. `npm run e2e:shots -- <dir>` runs the tests locally with `AF_SCREENSHOTS` for the
   reviewer (no comparison, no container).
5. **CI.** The product job `Web` and core's `Template smoke` run in the container
   (`container: image@digest`, `options: --ipc=host`) with `AF_BASELINES=1`; on failure a second
   step re-runs the end-to-end tests with `--update-snapshots=changed` and uploads
   `e2e/__screenshots__` as artefact `baselines` and `test-results` (expected, actual, diff) as
   `e2e-results`, retention 7 days. CI never commits.
6. **Protection.** `check_catalogue_changes.py` protects `web/e2e/state.ts`,
   `web/playwright.config.ts`, `web/scripts/baselines.mjs`, `web/scripts/e2e-shots.mjs` and the
   showcase baselines `web/e2e/__screenshots__/catalogue.spec.ts/` (they change only with core);
   the expected npm scripts gain `e2e:accept`, `e2e:update`, `e2e:shots`. Lint in `e2e/` (outside
   `state.ts`): value imports of `@playwright/test` and `@axe-core/playwright` forbidden (use
   `./state`; `import type`, as in #63's `motion.ts`, `scenario.ts` and `table.ts`, stays allowed);
   `.skip`, `.only`, `.fail`, `toHaveScreenshot` and `page.screenshot` forbidden; `test.fixme`
   needs a link `…/ai-factory-core/issues/<n>` in its title or the comment above it (a small rule
   defined in `eslint.config.js`). The rules that only a review checks are labelled
   `Checked by: review (ui)` instead of #63's `review (#61)` (`design/UX.md`, `design/DESIGN.md`,
   `scripts/tests/test_design_rules.py`); axis `ui` reads them by that label.
7. **Anti-slop lint** (product code outside the catalogue and blocks, research R2): gradient
   utilities (`bg-linear-*`, `bg-radial-*`, `bg-conic-*`, `bg-gradient-*`, `from-*`, `via-*`,
   `to-*`) and `bg-clip-text`; `animate-*` (use the catalogue's Spinner or Skeleton);
   `transition-all` (everywhere, including the catalogue); one-sided borders wider than 1 px
   (`border-l-2` … `border-e-8`); `tracking-*`, `leading-*`, `text-justify`; `clip-path`
   utilities; a `Card` inside a `Card` in one file. Each message names the alternative; each rule
   has a seeded test in `eslint.rules.test.ts`.
8. **Axis `ui` in `af-code-review`.** Step 3 adds `ui` by class and drops the "UI review" line;
   a new step "Screenshots" for axis `ui`: in a product `npm run e2e:shots -- <scratch>` in
   `web/`; in core, `factory init` of a scratch product from the working tree, `npm ci`,
   `npx playwright install chromium`, then the same; changed baselines from the range are
   extracted as before and after; on failure the review stops with the reason. Inputs of axis
   `ui`: the usual ones plus `UX.md`, `DESIGN.md`, the catalogue index (product:
   `.factory/design/…`, `web/src/components/ui/README.md`; core: `design/…` and the scratch
   product's index), the screenshot directory and the before/after list.
9. **Checklist `references/axis-ui.md`.** Sections in order: (1) catalogue use and E1–E10, (2)
   `UX-…` rules, (3) fit to the job per user story, (4) end-to-end coverage of acceptance states,
   (5) patterns – the reviewer-only anti-patterns of R2 and the cognitive-load and heuristic
   questions of the rubric, (6) Vercel guidelines (`references/web-interface-guidelines.md`).
   Severity: (1)–(2) P0 for a MUST rule, P1 otherwise; (3)–(4) P1; (5)–(6) at most P2 unless the
   finding is also a `UX-…` rule. Adapted text: `references/ui-patterns.md` with a header naming
   the upstream commit and the changes, plus `references/LICENSE-impeccable.txt` (Apache-2.0)
   and `references/LICENSE-web-interface-guidelines.txt` (MIT); the guidelines file is the
   upstream `command.md` unchanged (hash recorded in `docs/tech.md`, checked by a core test).
10. **Agent and overrides.** `af-reviewer`: axes list adds `ui`; for `ui` it reads the screenshot
    files it is given (images) and judges what they show. `af-code-review` and `af-pr`: the
    override reason is copied verbatim in the language the maintainer used; the `standards`
    checklist lists it as a language exception.
11. **`af-ui`.** Step 3 names `checkState` for every acceptance state, and the baseline commands
    (`e2e:accept`, `e2e:update`); a visual change needs updated baselines in the same pull request.
12. **ADR-0037** *UI review and quality gates – the `ui` axis, visual baselines, community patterns
    in core's standard* (options: tool no / patterns yes; plus `detect`; plus `critique`; review
    without screenshots; snapshots core only); supersedes ADR-0015 on acceptance (ui-ux-pro-max and
    Impeccable leave as tools; Emil Kowalski's skills, Motion AI Kit, Figma and Mobbin MCP move to
    F2.2's decision); quarterly scan of community patterns; language exception for override
    reasons; revisit trigger: pilot reviews miss recurring aesthetic issues. **FR-24** (proposed):
    a pull request that changes UI files gets a `ui` review on screenshots, and its visual changes
    are compared with approved baselines.

## Implementation notes

- Decision 2, screenshot extent (2026-12-01, found in implementation): `checkState` compares and
  saves a screenshot of the **viewport** (1280 × 720, Desktop Chrome), not the full page. A
  full-page capture resizes the page: Base UI closes the open select (the catalogue test then
  times out) and the fixed app shell is stretched over the page height. A state below the fold
  is scrolled into view by its test before `checkState`. Everything else in decision 2 holds.
- Decision 7, `transition-all` everywhere: the catalogue used it in `button`, `badge`,
  `switch`, `tabs` and the sidebar rail; `postprocess.py` (and the sidebar patch) now write
  `transition` instead, which animates the same visible properties.
- Review round 1 (2026-12-01): the projects use a 1280 × 1080 viewport, so a whole page of the
  reference application is in the compared screenshot, and the catalogue test checks each lower
  section of the showcase at rest. The eval fixture of `af-roadmap` overwrote
  `web/src/mocks/handlers.ts` with a version from before #63 (no activity and settings mocks),
  so the end-to-end tests of every eval product failed and no screenshots could be taken; its
  `prototype/web/src/mocks/handlers.ts` now keeps the template's handlers.
- Review round 2 (2026-12-01): the failure on page errors listens to `pageerror` of every page of
  the context; the context's `weberror` did not fire for an uncaught error in this setup, which a
  new test (`e2e/check-state.spec.ts`) showed. An error thrown in a timer is run by the fixed
  clock and only logged, so it does not fail a test. Core's class `ui` also lists
  `stacks/react/template/playwright.config.ts`.
- Review round 3 (2026-12-01): the collected errors stay private to the fixture
  (`collectUncaughtErrors`, `expectNoUncaughtErrors`; a test checks both on a context of its own),
  and e2e lint rejects any `.skip`, `.only` or `.fail` (also on `testInfo` and `test.info()`) and
  a destructured `test`.
- Control runs in CI (2026-12-01, maintainer's choice: fix in this pull request): the visual gate
  found a catalogue defect. A data-table row that comes back while it is still leaving (a sort,
  then a page in server mode) resumed from its exit values and stayed 24 px to the right, because
  the row motion returned only `y`; it now returns `x` too (`blocks/data-table/data-table.tsx`).
  Reproduced locally without the helper in 3 of 8 runs before and 0 of 16 after;
  `e2e/activity.spec.ts` asserts that no row keeps a transform. A scan of every motion in the
  catalogue found no other property that `exit` or `initial` sets and `animate` does not return.
  The sidebar's menu skeleton had a random width; `postprocess.py` fixes it at 70 %. Other
  stabilisers found by the control runs: scroll to the page title before three states, the
  pointer moved away before a capture (`{ hover: true }` keeps it for tooltips), a wait for
  JavaScript springs, `--init` in the container, and `failOnFlakyTests` there.
- Review round 4 (2026-12-01): a row in "after create" showed a hover tint that the default
  per-pixel threshold (0.2) hid, so a baseline taken before the pointer was moved away never
  failed and was never re-rendered; the comparison now uses `threshold: 0` and every stale
  baseline is re-rendered once. Open toasts are paused before a capture (a window blur), so a
  slow runner cannot capture one leaving. `npm run e2e:update` renders amd64 like CI.
- Control runs (2026-12-01): an exact comparison showed 9–13 pixels of rendering noise (a
  tooltip arrow, glyph edges); with the maintainer's consent the comparison allows a per-pixel
  threshold of 1 % and at most 25 pixels per capture. A popup hands the focus back after its exit
  animation, so the tests wait for the focus before the next step (activity, tasks, catalogue).
- Control series at `6bdd4d5` (2026-12-01): one run of five failed on about 200 pixels of a
  blurred popup shadow, invisible to the eye. Within the maintainer's consent to loosen the
  thresholds slightly for noise only, the limit is 250 pixels per capture (0.02 %) at 1 % per
  pixel: a hovered button, a token or a spacing change is a thousand pixels or more; a one-digit
  text change may stay under it and is caught by the tests' text assertions. A test checks that
  `checkState` pauses open toasts (settings saved, toast still shown 6 s later).

## Design

### Phase A – File class and core profile
`generator/factory/policies.py` (`ui`), `profile.py` (stack `ui` only with `ui: true`; core key
`file-classes:`), `stacks/react/stack.yaml`, `.factory/factory.yaml`, regenerated
`.factory/file-classes.json`; tests in `generator/tests/test_sync.py` / `test_profile.py`.

### Phase B – Template: helper, configuration, scripts, lint
`e2e/state.ts`, `playwright.config.ts`, `scripts/baselines.mjs`, `scripts/e2e-shots.mjs`,
`package.json` scripts, `eslint.config.js` (e2e and anti-slop rules) and `eslint.rules.test.ts`;
#63's specs on `checkState`.

### Phase C – Protection and CI
`scripts/ci/check_catalogue_changes.py` (+ tests); `stacks/react/managed/ci.yml` job `Web` in the
container with artefacts; core `.github/workflows/ci.yml` `Template smoke` in the container;
`scripts/tests/test_playwright_pins.py` (digest and version agree). First CI run creates the
baselines (artefact), which are accepted into `stacks/react/template/e2e/__screenshots__/`; three
runs show no difference.

### Phase D – Review
`skills/af-code-review/SKILL.md`, `references/axis-ui.md`, `references/ui-patterns.md`,
`references/web-interface-guidelines.md`, the two licence files, `references/review-record.md`,
`references/axis-standards.md` (language exception), `agents/af-reviewer.md`,
`skills/af-pr/SKILL.md` (verbatim overrides), `skills/af-ui/SKILL.md`; evals in
`skills/af-code-review/evals/` (UI branch with a broken `UX-…` rule and a wrong block,
backend-only branch, Polish override) with results in `specs/061-ui-review-gates/evals-results.md`.

### Phase E – Decisions and docs
ADR-0037, `docs/adr/README.md`, FR-24; `docs/tech.md` (axis `ui`, pins: image digest, Vercel and
Impeccable commits and hashes), `docs/structure.md` (`e2e/state.ts`, `e2e/__screenshots__/`),
`AGENTS.md` (one bullet), stack sections, `docs/runbooks/visual-baselines.md`; core CI `Init smoke`
asserts class `ui` in the `react` product's `.factory/file-classes.json`.

## Order
Wait for #63 → rebase → A → B → C (baselines from CI) → D → E → every check, Init smoke and
Template smoke → `af-code-review` (with axis `ui`) → `af-pr`.

## Risks
- **Flaky snapshots** (fonts loading, animations, time): the helper waits for fonts and
  animations, fixes the clock and disables animations; SC-006 proves stability before merge.
- **CI time and image size**: the image is large; one pull per job, Chromium preinstalled (no
  `playwright install` download).
- **Baselines churn** on every UI change: intended (visible image diffs); `e2e:accept` keeps it to
  one command; the showcase baselines change only with core.
- **Playwright upgrade coupling**: the image digest and the npm pin must move together; the core
  test fails when they do not.
- **#63 still moving**: the plan assumes its helper and specs; anything renamed there is handled
  on rebase.
- **Reviewer cost**: one more subagent with images per UI change; screenshots are limited to the
  states the tests scan.
