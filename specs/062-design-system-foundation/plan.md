# Implementation Plan: Design system foundation – Base UI catalogue, organisation tokens and managed distribution

**Branch**: `feat/62-design-system-foundation` | **Date**: 2026-11-30 | **Spec**: [spec.md](spec.md)

**Input**: Feature specification from `specs/062-design-system-foundation/spec.md`; facts in
[research.md](research.md) (shadcn CLI 4.23.1 with Base UI and `mira`, `@google/design.md` 0.4.0
with OKLCH, licences, change protection).

## Summary

Core gets a UI catalogue for stack `react`: shadcn/ui components on Base UI in the style and font
the maintainer picks from a visual spike, kept in shadcn registry format under
`stacks/react/catalogue/`. `factory init` materialises it into `web/src/components/ui/` with a
hash lock in `.factory/ui.lock.json`; product lint and a product CI check keep it unchanged.
Tokens come only from the organisation: `DESIGN.md` v1 (OKLCH) plus DTCG sidecars for dark mode
and motion, generated into the shadcn stylesheet structure. Lint confines primitives, motion,
icons and UI libraries to the catalogue and bans raw interactive elements in features. Skill
`af-ui` teaches agents to compose from the catalogue. ADR-0031, ADR-0032 and FR-20 are added as
`proposed`.

## Technical Context

**Language/Version**: Python 3.11+ (generator, CI check); Node 26 ES modules (stack scripts); TypeScript 6.0 / React 19.3 (catalogue); Markdown (skill, docs)

**Primary Dependencies**: new in the template: `@base-ui/react` 1.9.0, `shadcn` 4.23.1 (runtime CSS), the chosen font package (Geist, chosen in the spike; pin from the research-agent note), `yaml` 2.9.1 promoted to direct; removed: `radix-ui`. Exact pins and lockfile from the vault research and a regenerated lockfile.

**Storage**: files in the repository

**Testing**: `unittest` (`generator/tests/`, `scripts/tests/`); Vitest in the template (`eslint.rules.test.ts`, new `tokens.rules.test.ts`, `catalogue.rules.test.ts`); Playwright + axe (light, dark, reduced motion); Init smoke and Template smoke; `af-ui` evals by hand

**Target Platform**: macOS and Linux; GitHub Actions `ubuntu-latest`

**Project Type**: process tooling and a stack template

**Performance Goals**: no regression of Template smoke duration beyond the extra e2e runs (two modes, reduced motion)

**Constraints**: one distribution channel (ADR-0021); no network in products' CI beyond `npm ci`; shadcn CLI only for authoring in core; licence gate; skills tool-neutral (ADR-0008)

**Scale/Scope**: ~16 catalogue files, registry manifest, init change, 1 CI check, 3 template scripts, lint rules, tokens v1 with 2 sidecars, reference slice update, 1 skill with evals, 2 ADRs, 1 FR, docs; spike (3 variants × 2 fonts × 2 modes)

## Constitution Check

| Principle | Status |
|---|---|
| I. Spec-driven, built with itself | Pass – full path; review with `af-code-review` |
| II. Specs are history, `docs/` is living state | Pass – `docs/tech.md`, `docs/structure.md`, `AGENTS.md`, stack sections, registers updated |
| III. Stable identifiers | Pass – FR-20, ADR-0031, ADR-0032 are the next free IDs on `develop` `cc0614d` |
| IV. No fork of Spec Kit | Pass |
| V. One source, two agents | Pass – `af-ui` tool-neutral; the catalogue index is plain Markdown |
| VI. Guardrails are checks | Pass – catalogue lock (lint), catalogue changes (CI), imports and raw elements (lint), tokens (lint), axe (e2e) |
| VII. Decisions are recorded | Pass – ADR-0031, ADR-0032 |
| VIII. English, attributed, reviewable | Pass |

Re-checked after design: no change.

## Decisions taken in planning (for the maintainer's approval)

1. **Catalogue layout in core.** `stacks/react/catalogue/registry.json` (shadcn registry schema:
   `items[]` with `name`, `type: registry:ui`, `description`, `dependencies`, `files[]`) plus the
   item files under `stacks/react/catalogue/ui/`, a `README.md` (authoring procedure) and the
   shadcn/ui MIT notice. A new `stack.yaml` key `catalogue: catalogue/registry.json` tells init
   where it is; the stack package contract (ADR-0024) grows by this key (ADR-0031).
2. **Materialisation.** Init copies every item file to `web/src/components/ui/<file>` (mode
   preserved), writes `web/src/components/ui/README.md` – the catalogue index for agents (name,
   description, import line) generated from `registry.json` – and `.factory/ui.lock.json`
   (`{"schema": 1, "core-commit": …, "files": {"web/src/components/ui/button.tsx": "<sha256>", …}}`).
   The template no longer contains `src/components/ui/`. Init refuses a template file that
   collides with a catalogue file (existing collision rule).
3. **Two checks.** `web/scripts/check-catalogue.mjs` (part of `npm run lint`): the files under
   `src/components/ui/` equal the lock (missing, extra, changed → error naming the file and "the
   catalogue is owned by ai-factory-core"). `scripts/ci/check_catalogue_changes.py` (managed into
   `react` products, job `Catalogue` in `react.yml`, pull requests only): fails when the diff
   against the merge base touches `web/src/components/ui/**` or `.factory/ui.lock.json`, unless
   the head branch starts with `sync/`; a release from `develop` into `main` is skipped (see
   Implementation notes).
4. **Token pipeline.** `design/DESIGN.md` v1 (light values in OKLCH, typography scale 12/13/16/
   20/24/30 with base 13 after the spike (spec, Clarifications), `--radius` and its shadcn scale, spacing in 4 px steps, shadcn semantic
   names incl. `chart-1..5` and `sidebar-*`), `design/tokens/dark.tokens.json` (DTCG, same names)
   and `design/tokens/motion.tokens.json` (DTCG `duration` ×3, `cubicBezier` ×3). All three are
   managed into products under `.factory/design/`. `web/scripts/tokens.mjs` (replaces
   `check-tokens.mjs`): `npm run tokens` writes `src/styles/tokens.css` (`:root`, `.dark`,
   `@theme inline`, motion variables), `--check` (in lint) fails on drift, `--dtcg <file>` writes the
   merged DTCG export (used by core CI's artefact). `designmd lint` still runs on `DESIGN.md`.
   Values are proposals refined by the spike; the contrast of every foreground/background pair is
   checked in light and dark by a unit test (WCAG AA 4.5:1 text, 3:1 borders and focus ring).
5. **Lint rules (features and app, not the catalogue).** `no-restricted-imports` for
   `@base-ui/react`, `radix-ui`, `@radix-ui/*`, `motion`, `motion/*`, `framer-motion`, icon sets
   other than `lucide-react`, and UI libraries (`@mui/*`, `@mantine/*`, `@chakra-ui/*`,
   `@heroui/*`, `antd`, `@fluentui/*`, `react-bootstrap`); `no-restricted-syntax` on JSX
   `button`, `input`, `select`, `textarea`, `dialog` naming the catalogue component; existing
   token rules unchanged. The catalogue directory gets only the token rules it can satisfy.
6. **Dark mode and motion in the app shell.** A small `theme` module in the catalogue
   (`theme-provider.tsx`: class `dark` on `<html>`, system preference by default, the choice kept
   in `sessionStorage`; `mode-toggle.tsx`); `TooltipProvider` and `Toaster` in `app/`. Reduced
   motion: the motion tokens collapse to 0 ms for transforms under
   `@media (prefers-reduced-motion: reduce)` in the generated stylesheet.
7. **Skill `af-ui`** (`metadata.scope: "stack:react"`): read `web/src/components/ui/README.md`
   first; compose; tokens only; never write primitives, icons, tokens or files in
   `src/components/ui/`; a missing component → stop and draft a core request (issue text);
   follow the reference slice; run `npm run lint` and e2e. Evals: build a form screen; ask for a
   missing date picker; ask to "make the button pink"; PL and EN.
8. **FR-20** (proposed): products with a UI use only the core catalogue and organisation tokens,
   enforced by lint and CI.

## Design

### Phase A – Spike (first task; decides style and font)
In scratch products made by init from this branch's base: shadcn `mira` (Base UI), shadcn
`rhea` (Base UI), coss ui (its registry, Base UI); each renders the same formula-maker screen –
page header, data table (10 rows, numeric columns with tabular figures, row actions menu,
status badges), a form in a card (field, input, select, checkbox, textarea, validation error),
an open dialog, a toast – at 1440×900, with Inter and with Geist, light and dark: 12 PNGs in
`specs/062-design-system-foundation/spike/` (each under 1 MB), plus an artifact page with them
side by side for the maintainer. The choice and its reason go into the spec's Clarifications.
Only the winning variant's code continues.

### Phase B – Catalogue in core
Author the chosen variant with the pinned CLI (R1) in a scratch product; set `iconLibrary:
lucide`; copy the item files into `stacks/react/catalogue/ui/`; write `registry.json` with
descriptions; MIT notice; `README.md` authoring procedure (re-run the CLI at the pin, copy,
`--diff` against the previous version, update pins).

### Phase C – Generator and init
- `generator/factory/profile.py`: `stack_options` reads `catalogue` (path under the stack,
  must exist and parse; items' files must exist; names unique).
- `generator/factory/init.py`: add catalogue files, the index and the lock to the plan (kind
  managed); lock uses SHA-256 of the written bytes; `core-commit` as in the profile.
- Tests: `generator/tests/test_init.py` (files and modes, index content, lock content, collision
  with a template file, missing catalogue file), `test_sync.py` if `stack_options` validation is
  shared.

### Phase D – Template and stack
- `package.json`/lockfile: add `@base-ui/react`, `shadcn`, font, `yaml`; remove `radix-ui`;
  scripts `lint` = eslint + `tokens.mjs --check` + `check-catalogue.mjs` + licences; `tokens`.
- `components.json`: `style: base-<chosen>`, `iconLibrary: lucide`.
- `src/styles/globals.css`: imports of `tw-animate-css`, `shadcn/tailwind.css`, the font,
  `tokens.css`; `@custom-variant dark`.
- `scripts/tokens.mjs`, `scripts/check-catalogue.mjs`; `tokens.rules.test.ts` (generation,
  drift, contrast pairs in both modes), `catalogue.rules.test.ts` (lock check: unchanged passes;
  edit, delete, add fail).
- `eslint.config.js` + `eslint.rules.test.ts`: decision 5 rules with a positive and a negative
  (inside the catalogue) case each.
- `scripts/check-licenses.mjs`: OFL-1.1 allowed for font packages only.
- Reference slice `tasks`, `app/`: use catalogue components (table, badge, dialog, toast,
  field), the theme provider and mode toggle; e2e: each page test runs in light and dark (two
  Playwright projects) with axe, plus one reduced-motion run.
- `stack.yaml`: `catalogue:`; `managed:` gains `design/tokens/*.json` →
  `.factory/design/tokens/` and `scripts/ci/check_catalogue_changes.py`.
- `managed/ci.yml`: job `Catalogue` (pull requests, `fetch-depth: 0`); job `Web` unchanged
  commands plus the e2e matrix inside Playwright config.
- `sections/tech.md`, `sections/structure.md`: catalogue, ownership, tokens, dark mode, motion,
  lint rules, how to request a component.

### Phase E – CI check, skill, docs
- `scripts/ci/check_catalogue_changes.py` + `scripts/tests/test_check_catalogue_changes.py`
  (temporary git repositories: unchanged passes; file change fails; lock-only change fails;
  `sync/` head passes; a release from `develop` into `main` skipped, a hotfix into `main`
  checked).
- `skills/af-ui/` (SKILL.md, `evals/evals.json`, results in `specs/062-*/evals-results.md`).
- Core CI: `Init smoke` asserts the catalogue, index and lock in the `react` product and their
  absence in the `--ui none` product; `Template smoke` uploads the merged DTCG export as an
  artefact (`design-tokens.json`).
- `design/DESIGN.md` v1 + sidecars; ADR-0031 (architecture; amends ADR-0024: stack contract key
  `catalogue`, tokens from managed files only, no product `DESIGN.md`; refines ADR-0021: the
  catalogue rides the one channel; ADR-0015 is not superseded here – #61 does that), ADR-0032
  (visual foundation: Base UI, style and font with the spike evidence, dark mode, motion tokens,
  `motion` confined to the catalogue, Figma later with DTCG); `docs/adr/README.md`; FR-20;
  `docs/tech.md` (pins with version, commit, date; catalogue authoring and upgrade procedure;
  token pipeline), `docs/structure.md`, `AGENTS.md` (the catalogue is owned by core; never edit it
  in a product; how to request a component).

## Order
Spike (A) → maintainer's choice → catalogue in core (B) → generator and init (C) → template and
stack (D) → CI check, skill, docs (E) → all checks, Init smoke, Template smoke → `af-code-review`
→ `af-pr`.

## Risks
- The spike reveals that coss ui needs a different setup (its registry, extra dependencies):
  bounded to the spike; losing variants are discarded.
- `@google/design.md` releases light/dark and motion: the sidecars then move into `DESIGN.md`
  (a later change, recorded in ADR-0032).
- Existing products made before this feature: no migration until product sync (F2.3); the
  pilot products are not created yet.
- `shadcn` as a runtime dependency only for `shadcn/tailwind.css`: if that becomes a problem,
  `eject` the CSS into the catalogue (documented option).

## Implementation notes (deviations from the plan, 2026-11-30)
- **The stylesheet is part of the catalogue.** `globals.css` and `tokens.css` are catalogue
  items with targets in `src/styles/`, covered by the lock and the `Catalogue` job like the
  components. Otherwise a product could declare its own `@theme` tokens in `globals.css` and
  pass lint, against FR-006.
- **No `shadcn` package in products.** The `shadcn` package carries the CLI (32 dependencies,
  among them an MCP server and network clients); only its `dist/tailwind.css` is needed. It is
  copied unchanged into `catalogue/styles/shadcn.css` (the "eject" option of the Risks
  section), so products install no part of the CLI.
- **Protected paths.** The `Catalogue` job also protects `.factory/design/`, the enforcing
  scripts (`web/scripts/check-catalogue.mjs`, `web/scripts/tokens.mjs`, the check itself) and
  `.github/workflows/react.yml`, and runs the check as it is at the merge base.
- **Contrast checks.** The token test covers text pairs (4.5:1), text on the catalogue's
  translucent surfaces (composited as a browser does) and the focus ring (3:1). Borders are
  low-contrast separators: rhea identifies controls by their fill and label, so a 3:1 border
  rule is not applied. The `af-ui` evals found `destructive` text at 4.26:1 on an invalid
  field; the token was darkened (Tailwind red-700) and the composite pairs added.
- **Motion defaults.** Besides replacing literal values in components, the generated
  stylesheet sets the default duration and easing of enter and exit animations and of
  transitions from the tokens, so components without explicit classes follow them too.
- **DTCG export** groups colours as `light.color` and `dark.color`; DTCG 2025.10 has no mode
  construct.
- **No `motion` pin yet.** FR-012 lists `motion` among the pins, but no v0 component uses it
  (research R1); lint already confines it to the catalogue. Its pin (14.14.0 in the vault
  research) is added with the first catalogue component that needs it (#63).
- **Protected lint.** The `Catalogue` job also protects `web/eslint.config.js` and
  `web/scripts/check-licenses.mjs`, and requires
  the `lint` script of `web/package.json` to stay exactly the stack's; it checks hotfix pull
  requests into `main` too (only a release from `develop` is skipped). A `sync/` branch is
  trusted by name until product sync (F2.3) can verify it (ADR-0031, consequences).
- **Catalogue showcase.** `src/app/CatalogueShowcase.tsx` (at `/#catalogue`) and
  `e2e/catalogue.spec.ts` render every catalogue component and scan each state with axe in
  both modes (US4); `skills/af-prototype/references/build.md` points features at `af-ui`.
- **ESLint cannot be switched off from product code.** The `lint` script runs ESLint with
  `--no-inline-config` (no `eslint-disable` or `/* eslint … */` comment takes effect) and
  `-c eslint.config.js` (a nested configuration is ignored); the `Catalogue` job keeps the
  script exact. `check-catalogue.mjs` also rejects stylesheets outside `src/styles/` and
  styles in `index.html`, and CSS-in-JS libraries join the restricted imports; ESLint also
  rejects stylesheet imports other than `@/styles/globals.css` and JSX `<style>` or
  `<link rel="stylesheet">`, and the `Catalogue` job holds every npm script of
  `web/package.json` exact (no `prelint` or install lifecycle script) (review rounds 4–9).
