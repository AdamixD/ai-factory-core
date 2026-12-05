# Implementation Plan: Design system catalogue v1 – Operate blocks, routing and the UX standard

**Branch**: `feat/63-design-system-catalogue` | **Date**: 2026-12-01 | **Spec**: [spec.md](spec.md)

**Input**: Feature specification from `specs/063-design-system-catalogue/spec.md`; facts in
[research.md](research.md) (new shadcn items, TanStack Table v9 and Router APIs, motion with Base
UI, react-hook-form with Zod 4, bundle sizes, content licences).

## Summary

The catalogue of stack `react` grows from components to blocks. Core adds the 19 shadcn
components the blocks need and a new registry item type `registry:block`, materialised into
`web/src/components/blocks/` under the same lock and `Catalogue` job as v0. The blocks – app
shell (variant inset), page layout, data table (TanStack Table, client and server mode, URL
state, faceted filters, selection with bulk actions), form page and settings (react-hook-form
with Zod, GOV.UK error summary), page states, confirmation dialog – take their text from `en` and
`pl` dictionaries. Routing becomes TanStack Router, defined in `src/app/routes.tsx` and reached
from features only through catalogue adapters. `motion` animates surfaces, page changes, rows and
the bulk action bar inside the catalogue. `design/UX.md` (rules with IDs, sources, catalogue
mapping, checks) is managed into products; `DESIGN.md` gains E1–E10 with their checks. The
template's reference slice becomes a reference application built from the blocks. ADR-0035,
ADR-0036 and FR-23 are added as `proposed`.

## Technical Context

**Language/Version**: Python 3.11+ (generator, core tests); Node 26 ES modules (stack scripts); TypeScript 6.0 / React 19.3 (catalogue, template); Markdown (UX standard, skill, docs)

**Primary Dependencies**: new in the template, exact pins from the vault research (research.md): `@tanstack/react-table` 9.3.1, `@tanstack/react-router` 1.170.46, `motion` 14.14.0, `react-hook-form` 7.92.0, `@hookform/resolvers` 7.0.10; new catalogue items from shadcn CLI 4.23.1 (no new npm dependency); regenerated lockfile

**Storage**: files in the repository; the reference application's data in the MSW mock API

**Testing**: `unittest` (`generator/tests/`, `scripts/tests/`); Vitest in the template (blocks: URL state, dictionaries, form page, data table; lint-rule tests); Playwright + axe (light, dark, reduced motion) on the reference application and the showcase; bundle budget check after `npm run build`; Init smoke and Template smoke; `af-ui` evals by hand

**Target Platform**: macOS and Linux; GitHub Actions `ubuntu-latest`

**Project Type**: process tooling and a stack template

**Performance Goals**: motion code ≤ 55 kB gzip; the reference application's data table renders 1,000 rows in client mode without visible lag (pagination 25)

**Constraints**: one distribution channel (ADR-0021); products never run the shadcn CLI; libraries behind the catalogue (lint); licence gate; skills tool-neutral (ADR-0008); router PR #65 has priority on shared docs (rebase after its merge)

**Scale/Scope**: ~20 new catalogue components, ~20 block files in 8 blocks, 2 dictionaries, generator change (one item type, one directory), 2 checks extended, lint rules, reference application (4 routes), e2e suites, `UX.md` (~35 rules), E1–E10, 1 skill update with evals, 2 ADRs, 1 FR, docs

## Constitution Check

| Principle | Status |
|---|---|
| I. Spec-driven, built with itself | Pass – full path; review with `af-code-review` |
| II. Specs are history, `docs/` is living state | Pass – spec 062 unchanged (T024 recorded in spec 063); `docs/`, stack sections, catalogue README updated |
| III. Stable identifiers | Pass – ADR-0035, ADR-0036, FR-23 follow the IDs taken by #65 (ADR-0033/0034, FR-21/22) |
| IV. No fork of Spec Kit | Pass |
| V. One source, two agents | Pass – `af-ui` and `UX.md` are tool-neutral Markdown |
| VI. Guardrails are checks | Pass – lock and `Catalogue` job cover blocks and `UX.md`; lint confines router, table, form and motion libraries; UX and E rules link to the tests that check them; a core test keeps those links valid |
| VII. Decisions are recorded | Pass – ADR-0035 (routing), ADR-0036 (blocks and UX standard) |
| VIII. English, attributed, reviewable | Pass – the Polish dictionary is product UI data (language exception, ADR-0023, recorded in ADR-0036) |

Re-checked after design: no change.

## Decisions taken in planning (for the maintainer's approval)

1. **Blocks in the registry.** A new item type `registry:block`; each file of a block names its
   `target` under `src/components/blocks/` (multi-file blocks in a sub-directory, for example
   `blocks/data-table/toolbar.tsx`). The generator adds `src/components/blocks/` to the
   directories the catalogue owns; the index `src/components/ui/README.md` gains a "Blocks"
   table (import line and purpose). `check-catalogue.mjs` and `check_catalogue_changes.py`
   protect the new directory. Blocks import catalogue components only through
   `@/components/ui/*`.
2. **Libraries behind the catalogue.** Like primitives and motion in #62, product code may not
   import `@tanstack/react-table`, `@tanstack/table-core`, `react-hook-form` or
   `@hookform/resolvers`; `@tanstack/react-router` and `@tanstack/router-core` only in
   `src/app/routes.tsx`. The blocks re-export what features need (column helpers and the
   `ColumnDef` type, form field components and `useWatch`, the typed `Link` and URL state hooks),
   so replacing a library is a change in core.
3. **Routing.** `src/app/routes.tsx` (template, owned by the product) builds the route tree in
   code: `validateSearch` with the data table's search schema helper, `staticData: { title }` for
   breadcrumbs and the document title, `defaultPendingComponent`, `defaultErrorComponent` and
   `defaultNotFoundComponent` from the states block, browser history, and the `Register`
   declaration for typed links. `App.tsx` renders `AppRouter` from `routes.tsx`. The app shell
   reads the matched routes for the active navigation item, breadcrumbs and `document.title`.
4. **Data table.** `DataTable` takes `columns`, `mode: "client" | "server"`, `data` (client) or
   `fetchPage(state) → { rows, total }` (server), `filters` (faceted columns with their options),
   `search` (placeholder and columns), `selection` with `bulkActions`, and an `empty` slot. State
   (search, filters, sort, page, page size) comes from `useUrlState(schema)`; `tableSearch()`
   builds the Zod schema with defaults (page 1, page size 25 of 10/25/50/100) and `.catch`
   fallbacks for invalid values. Column helpers render numbers (right-aligned, tabular, `Intl`),
   dates, status (dot and text) and row actions. Client mode warns in development above 1,000
   rows. Pattern from tablecn (MIT, `6986d7e7`), rewritten without `nuqs`.
5. **Form page and settings.** `FormPage` takes a Zod `schema`, `defaultValues`, `onSubmit` that may
   return field errors from the API, sections (`FormSection` title, description, fields), and the
   actions; it renders the error summary ("There is a problem", links to fields, focus on submit
   failure), inline errors, the pending submit, and blocks navigation with unsaved changes
   (router `useBlocker` through the adapter, plus `beforeunload`). `SettingsPage` is the same
   machinery with save enabled only when dirty and a toast on success. Field components
   (`FormInput`, `FormSelect`, `FormCheckbox`, `FormSwitch`, `FormRadioGroup`, `FormTextarea`)
   wrap the catalogue controls with `Field`, `FieldLabel`, `FieldDescription`, `FieldError` and
   "(optional)" for optional fields.
6. **Motion (spring character, maintainer's choice in the motion lab).** One `MotionProvider`
   (`LazyMotion features={domMax} strict`, `MotionConfig reducedMotion="user"`) in the app shell.
   `design/tokens/motion.tokens.json` gains two spring tokens, `spring.surface` (visual duration
   320 ms, bounce 0.16) and `spring.small` (260 ms, 0.12), as DTCG `duration` and `number`
   tokens. `tokens.mjs` generates `src/styles/motion.ts` (catalogue file: durations, curves and
   springs for `motion`) and adds `--ease-spring-surface` and `--ease-spring-small` to
   `tokens.css` as CSS `linear()` easings sampled from the same damped spring (`motion`'s
   visual-duration and bounce parameterisation; a unit test compares the samples with `motion`'s
   own spring generator). Animated with `motion`, entering on the spring and leaving on the exit
   curve: dialog, alert dialog and sheet (centred without transforms, R4), page change (fade with
   a small rise, keyed by route), data table rows (enter, exit, position layout when rows are
   added, removed or reordered), the bulk action bar and the switch between a state view and
   content. **On CSS with the spring easing**: toast (Base UI's stack, expand on hover and
   swipe) and the sidebar (width transition); dropdowns, selects, tooltips and popovers keep the
   fast curves. A shadcn file changed for motion is changed by a patch in `catalogue/patches/`
   that `postprocess.py` applies after the CLI copy (upgrade = re-run CLI, re-apply, read the
   diff). A lint rule forbids importing the `motion` component (only `m`, `LazyMotion`,
   `AnimatePresence`, `MotionConfig`, `useReducedMotion` and the features) even in the
   catalogue; `scripts/check-bundle.mjs`, part of `npm run build`, fails when the motion chunk
   exceeds 55 kB gzip. With reduced motion, springs and transforms collapse to opacity (motion's
   `reducedMotion`, and the existing reduced-motion block of `tokens.css` for CSS).
7. **Dictionaries and formats.** `blocks/i18n/en.ts` (type `Messages` derived from it) and
   `blocks/i18n/pl.ts` (`satisfies Messages`); `LocaleProvider locale="en" | "pl"` in the app
   shell; `useMessages()` and `useFormat()` (`Intl.NumberFormat`, `Intl.DateTimeFormat`, plural
   rules). A unit test compares the key sets. The template sets the locale in `src/app/App.tsx`.
8. **UX standard.** `design/UX.md` (managed into `.factory/design/UX.md`): frontmatter (`version`,
   attribution), then rules grouped by area (forms, actions, feedback, states, tables and
   filtering, navigation, content), each `### UX-<AREA>-<NN> <title>` with four fields: **Rule**
   (MUST / MUST NOT), **Source** (GOV.UK link with the OGL v3 attribution, Carbon link with
   "paraphrased", or "AI Factory"), **Implemented by** (catalogue component or block), **Checked
   by** (`lint: <rule>`, `unit: <file> › <test name>`, `e2e: <file> › <test name>`, or `review
   (#61)`). A core unit test (`scripts/tests/test_design_rules.py`) parses `UX.md` and the E1–E10
   section of `DESIGN.md`: unique IDs, all four fields, a source per rule, and every named test
   exists in the template with that name.
9. **E1–E10.** A section "Aesthetic rules" in the prose of `DESIGN.md` (still `designmd lint`
   clean), each rule with "Checked by". New deterministic checks now: shadows only in the
   catalogue (lint on `shadow-*` classes in product code; E6), status never by colour alone (status
   column helper requires a label, lint on status fills in product code; E10/UX), icon-only
   buttons named (lint; E7), focus ring visible on every interactive element (e2e keyboard
   pass; E8), tabular figures in numeric columns (e2e; E3), both modes (existing e2e projects;
   E2). E4 and E9 (density, subdued sidebar) and the one-accent part of E10 name review in #61.
   (Numbering as in `DESIGN.md`, which follows the order of spec US5.)
10. **Reference application.** Routes `/tasks` (data table, client mode, faceted status and owner
    filters, selection with bulk complete and delete), `/tasks/new` (form page), `/activity`
    (server mode over a paginated mock endpoint), `/settings` (settings page), `/catalogue`
    (showcase) and not-found. The domain `Task` grows (status, owner, priority, due date,
    estimate) with mock data of 120 tasks. E2E: one spec per page, every state scanned by axe in
    both projects; URL round-trips; reduced-motion run.
11. **ADRs and FR.** ADR-0035 *UI routing with TanStack Router behind catalogue adapters*
    (options: TanStack Router, React Router 7, none; consequences, reversal cost, revisit
    trigger). ADR-0036 *Catalogue v1: Operate blocks and the UX standard* (blocks managed,
    libraries behind the catalogue, react-hook-form, TanStack Table, motion scope within
    ADR-0032's boundary with spring tokens and toast and sidebar on a CSS spring easing, dictionaries with the language exception,
    `UX.md` and E1–E10 with checks, sources and licences). FR-23 (proposed): products with a UI
    follow `UX.md`; the catalogue implements and the checks enforce its automated rules.

## Design

### Phase A – Catalogue components
Author the 19 items with the pinned CLI (R1) in a scratch product; copy; extend `postprocess.py`
(hook move, unused import, motion tokens in new files); `registry.json` items with descriptions;
showcase sections for each.

### Phase B – Generator
- `generator/factory/catalogue.py`: `registry:block` (targets required, under
  `src/components/blocks/`), `OWNED` gains the directory, index "Blocks" table.
- Tests in `generator/tests/test_catalogue.py`: block targets, owned directory, index, lock,
  collision with a template file, a target outside the owned directories.

### Phase C – Stack checks, lint and pins
- `package.json` and lockfile: the five pins; `build` script runs `scripts/check-bundle.mjs`
  after `vite build` (the `Catalogue` job keeps scripts exact); `vite.config.ts` names the
  motion chunk.
- `check-catalogue.mjs`, `scripts/ci/check_catalogue_changes.py` (+ tests): blocks directory.
- `eslint.config.js` + `eslint.rules.test.ts`: library confinement (decision 2), router only in
  `routes.tsx`, `motion` component ban, `shadow-*` in product code; blocks directory scoped like
  the catalogue.
- `tokens.mjs`: also writes `src/styles/motion.ts` (catalogue file) from the motion sidecar;
  `--check` covers it.
- `stack.yaml`: `managed:` gains `design/UX.md` → `.factory/design/UX.md`.

### Phase D – Blocks
In the order the reference application needs them: i18n and motion provider → states and page
layout → app shell (with router adapters) → confirmation dialog → data table → form page and
settings. Each with Vitest tests for its logic and a showcase entry.

### Phase E – Reference application and e2e
`src/app/routes.tsx`, `App.tsx`, domain, API client, mock handlers (paginated endpoint),
features `tasks`, `activity`, `settings`; e2e specs per page in both modes with axe, URL
round-trips, keyboard focus pass, reduced motion; showcase updated.

### Phase F – Standard, skill, docs
`design/UX.md`, E1–E10 in `DESIGN.md`, `scripts/tests/test_design_rules.py`; `skills/af-ui`
(blocks and `UX.md` first) with evals in `skills/af-ui/evals/evals.json` and results in
`evals-results.md`; ADR-0035, ADR-0036, `docs/adr/README.md`, FR-23; `docs/tech.md` (pins,
blocks, routing, motion, dictionaries, UX standard), `docs/structure.md`, `AGENTS.md` (one
bullet), catalogue README, stack sections; core CI `Init smoke` asserts the blocks directory and
`UX.md` in the `react` product.

## Order
Phase A → B → C → D → E → F → all checks, Init smoke, Template smoke → `af-code-review` →
rebase on `develop` after #65 merges (shared docs, ID check) → `af-pr`.

## Risks
- **Size of the pull request.** Many files; mitigated by phase commits, generator and template
  tests, and the review record. A split (blocks vs UX standard) stays possible if review asks.
- **Motion patches on shadcn files** make upgrades a two-step procedure; patches are small and
  listed in the catalogue README.
- **Router adoption.** Developers and agents know React Router better; `af-ui`, the reference
  application, typed links and lint reduce mistakes; ADR-0035 keeps the reversal path.
- **Template smoke duration** grows with the e2e suites; bounded by one worker per project and
  scanning states, not every combination.
- **#65 merges first** and touches `AGENTS.md`, `docs/tech.md`, `docs/structure.md`, registers
  and `ci.yml`: rebase before the pull request; registers use union merge.

## Implementation notes (deviations from the plan, 2026-12-01)
- **`MotionProvider` is a catalogue component, not a block** (`ui/motion.tsx`, written in
  core): dialog, alert dialog and sheet need it, and components may not import blocks. It also
  holds the open state that keeps a popup mounted while it animates out (`usePopupOpen`), and
  `useMove`, which drops every transform from `initial`, `animate` and `exit` under reduced
  motion (otherwise the first frame of an enter is already moved). Unit tests skip animations
  (`MotionConfig skipAnimations` in Vitest's mode `test`).
- **Patches are applied by `postprocess.py` itself** (a strict unified-diff applier in Python,
  idempotent, `--check` fails when a patch is not applied), so authoring needs no `patch` or
  `git apply` with path rules.
- **The motion budget reads a module list.** Minified chunks do not reveal whether the full
  `motion` component is bundled; `vite.config.ts` writes `dist/.vite/modules.json` (rendered
  modules per chunk, paths relative to `web/`) and `check-bundle.mjs` fails on framer-motion's
  `render/components/motion/` modules or a motion chunk above 55 kB gzip (measured 50.7 kB).
- **Faceted filters use a `oneOf` filter function**: TanStack's `arrIncludesSome` filters
  array-valued cells, not one value among several.
- **`ButtonLink`** in the navigation block: Base UI's `Button` cannot render a link
  (`nativeButton`), so a link styled as a button is a `Link` with `buttonVariants`.
- **Typed links may leave out search parameters**: `routeSearch` declares the validator input
  as `Partial<T> & SearchSchemaInput`, so `Link to="/tasks"` type-checks and the defaults fill in.
- **Accessible names match visible text** (WCAG 2.5.3): the account and workspace menu
  triggers have no `aria-label` of their own.
- **The axe scan excludes Base UI's focus guards** (`[data-base-ui-focus-guard]`): visually
  hidden `aria-hidden` spans that hand the focus on; axe reports them as hidden focusable
  elements while a select is open. Nothing else is excluded.
- **The reference locale** is English; `localStorage.locale = "pl"` shows the Polish
  dictionary (the e2e Polish run uses it). The template has no language switch.
- **Products keep blocks in LF** (`web/src/components/blocks/** text eol=lf` in the common
  `.gitattributes`): blocks are hashed into the lock like components.
- **No console warning above 1,000 rows in client mode** (plan decision 4): GR-LOG-002 allows
  diagnostics only through the configured logger and the stack has no browser logger, so the
  limit is a rule of the UX standard (UX-TABLE-05, reviewed) and a note on the `data` property.
- **State views and content share one `AnimatePresence`** in the data table body: a state view
  (loading, error, empty, no results) fades in and leaves at once, and the rows enter on the
  small spring; `StateTransition` (states block) does the same for a region, on the spring.
- **Accessible names of catalogue components follow the locale**: `ui/labels.tsx` (written in
  core) holds them, `AppProviders` fills them from the dictionary, and patches make the sidebar
  and the toast use them (the mode toggle is core's own file).
- **`SettingsPage` lives in `form-page/form-page.tsx`** next to `FormPage` (T018 named a
  `settings-page.tsx`): both share the form machinery.
- **The showcase renders the blocks too** (data table, form page, route views) and its e2e test
  scans their states.
- **UX.md** has 43 rules in eight areas (`FORM`, `ACT`, `FEED`, `STATE`, `TABLE`, `FILTER`,
  `NAV`, `TEXT`); GOV.UK rules are adapted (not quoted) with the OGL v3.0 attribution, Carbon
  rules paraphrased; the source links were taken from the GOV.UK and Carbon index pages on
  2026-12-01.

## Checks (T030, SC-008)
Run on 2026-12-01 at `68563ee` (macOS arm64, Node 26.13; earlier runs at `020a6a5` and `764b686`):
- Template smoke (`AGENTS.md`, Checks): `npm ci`, lint, typecheck, 218 unit tests, build with
  the motion budget, 64 end-to-end tests (light and dark, axe on every state including the
  loading, error and empty states of the pages, reduced motion)
  – passed.
- Init smoke: every run step of the CI job `Init smoke` of `.github/workflows/ci.yml`,
  including the new step for the blocks, the index's blocks table and `.factory/design/UX.md`
  – passed.
- Every other check of `AGENTS.md` – passed, except `Review record`, which passes once the last
  review round has no open P0 or P1 finding.

