# Feature Specification: Design system foundation – Base UI catalogue, organisation tokens and managed distribution

**Feature Branch**: `feat/62-design-system-foundation`

**Created**: 2026-11-30

**Status**: Draft

**Input**: Issue #62, roadmap F1.6 PR 5a: the foundation of the AI Factory design system. The
maintainer's goals (2026-11-30): applications must use a component catalogue provided by core;
one visual identity across AI Factory applications; standardised UX; deviations caught in review;
fast, uniform development in the corporation; aesthetics in line with 2026, including motion.
Cites FR-11, FR-13; ADR-0008, ADR-0010, ADR-0011, ADR-0021, ADR-0022, ADR-0024, ADR-0026.
Adds FR-20 and ADR-0031, ADR-0032 (proposed).

## Clarifications

### Session 2026-11-30 (maintainer, decision cards after the vault research "Katalog komponentów UI, estetyka 2026 i Figma 2026-11-30")

- Q: How is the work split? → A: Three pull requests: this one (foundation), #63 (catalogue v1
  blocks and the UX standard), #61 (the UI review axis and quality gates, re-scoped). The earlier
  plan for #61 (a product `DESIGN.md` with overrides, Impeccable as design knowledge for
  generating UI) is withdrawn: with a mandatory catalogue, building UI means composing catalogue
  components, not choosing a visual direction.
- Q: How does the catalogue reach products? → A: One channel (ADR-0021): `factory init` (later
  product sync) copies the whole catalogue into the product as managed files and writes a lock of
  their hashes; product CI fails when a catalogue file differs from the lock. In core the
  catalogue is kept in shadcn registry format, so it is validated, listed for agents and diffable.
  Products never install catalogue items from a network registry. Rejected: `shadcn add` from a
  GitHub registry with a pin (a second channel; unsupported on GitHub Enterprise Server) and a
  private npm package (agents would see only types, not the source).
- Q: Which primitives? → A: Base UI (shadcn's default base since 2026-07-02; some new shadcn
  components exist only for it; coss ui, MIT, is built on it and is a source of variants).
  Rejected: staying on Radix (no longer the default), React Aria (best date and number i18n, but
  a smaller ecosystem around shadcn styles), Aceternity UI (no public licence, marketing style).
- Q: May a product have its own tokens? → A: No. Tokens come only from the organisation
  `DESIGN.md`; a product has no `DESIGN.md` of its own and no overrides. A product need (a new
  colour, a status) is a change in core for every application.
- Q: How is the style chosen? → A: By a visual spike before the style is frozen: the same
  formula-maker screen (data table, form, dialog, toast) in three variants – shadcn `mira`,
  shadcn `rhea`, coss ui – each with Inter and with Geist, in light and dark mode: 12 screenshots
  (PNG, under 1 MB each) in `specs/062-design-system-foundation/spike/`, shown on a review page.
  The maintainer chooses the style and the font.
- Q: Corporate brandbook? → A: Unknown. Core defines a neutral base designed so that a brandbook
  later replaces only token values (colours, font), with no change in products.
- Q: Dark mode? → A: In v1: light and dark tokens, every catalogue component tested in both
  modes, a mode switch in the app shell. `@google/design.md` 0.4.0 has no light/dark groups (only
  its unreleased `main`), so dark values live in a token sidecar until a release has them.
- Q: Motion? → A: CSS by default with six semantic tokens (three durations: instant, fast,
  surface; three curves: standard, enter, exit), animating only transform and opacity, honouring
  reduced motion. The `motion` library only inside catalogue components (lazy, strict, reduced
  motion from the user's setting); lint forbids it in product features. View Transitions after
  the pilot.
- Q: Figma? → A: Later (F2.2), only with an Organization or Enterprise plan and designers in
  Figma. Now: token names compatible with shadcn (one-to-one with Figma variables and shadcn
  Figma kits), a DTCG token export as a CI artefact, stable component and property names.
- Q: Catalogue v0 scope? → A: The components the spike screen needs: button, input, label,
  field, select, checkbox, textarea, table, dialog, toast, badge, card, dropdown-menu, tooltip,
  skeleton. Blocks (app shell, data table with filters, form page, settings, states) come in #63.
- Q: ADRs? → A: Two: ADR-0031 design system architecture (catalogue owned by core, one-channel
  distribution with a lock, organisation tokens only, enforcement by lint and CI, Figma later);
  ADR-0032 visual foundation (Base UI, style and font chosen in the spike, dark mode, motion).
- Q: Impeccable? → A: Decided in the grilling of #61; not part of this feature.

### Session 2026-11-30 (maintainer, decision cards after the visual spike)

- Q: Which style and font does the catalogue freeze? → A: shadcn `rhea` on Base UI
  (`components.json` `style: base-rhea`) with slightly smaller text, and Geist. Evidence: the 12
  screenshots in `spike/` (shadcn `mira` and `rhea` from CLI 4.23.1, coss ui from `cosscom/ui`
  `106c20b6`; Inter and Geist; light and dark) and the review page; measured in the browser
  (Inter, light): `mira` 12 px control text, 28 px controls, 41 px table rows, 10 px badges;
  `rhea` 14 px, 32 px, 45 px, 12 px; coss ui 14 px, 30–32 px, 49 px, 12 px. Reasons: `rhea` is a
  native shadcn style (authored and upgraded with the pinned CLI and `add --diff`), stays compact
  without `mira`'s 12 px control text, and looks current in both modes; coss ui has a different
  component API, `clsx` and `tailwind-merge` instead of `cn`, and no CLI upgrade path. "Slightly
  smaller" is an organisation token, not a component change: `--text-sm` is 13 px with an 18 px
  line height (controls stay 32 px), so the typography scale becomes 12 / 13 / 16 / 20 / 24 / 30
  with base 13 (screenshots `spike/rhea-geist-13px-light.png` and `-dark.png`). Geist replaces
  Inter as the organisation font; its npm package is pinned from a research-agent note. The
  `mira` and coss ui variants are discarded; only the screenshots stay.

### Amendments during implementation (2026-11-30, for the maintainer's review of the pull request)

- AC US1/3, FR-003, SC-001 and FR-20: a release pull request from `develop` into `main` is not
  checked by `Catalogue`, because it carries `sync/` updates that were merged into `develop`; a hotfix into
  `main` is checked (review round 2 and 3, R2-1, R3-2).
- FR-003 and FR-20 (reach of the check): besides the catalogue, the stylesheet and the lock,
  the `Catalogue` job fails a pull request that changes `.factory/design/`, the enforcing
  scripts, `web/eslint.config.js` or `.github/workflows/react.yml`, or any npm script of
  `web/package.json` (lint runs with `--no-inline-config`), so a product cannot switch the
  rules off or add scripts (review rounds 1–9).
- FR-012: `motion` is not pinned in this feature, since no v0 component uses it; lint already
  confines it to the catalogue, and its pin comes with the first component that needs it (#63)
  (R2-5, R3-5).

## User Scenarios & Testing *(mandatory)*

### User Story 1 - A new UI product starts with the organisation's catalogue, which it cannot change (Priority: P1)

The maintainer creates a `react` product with `factory init`. The product gets the whole catalogue
in `web/src/components/ui/` and a lock of its files. Any change to a catalogue file in the product
fails the product's lint; only core changes the catalogue.

**Why this priority**: The catalogue is the base of uniformity; without protection it drifts on
the first day.

**Independent Test**: Create a product, change one class in `web/src/components/ui/button.tsx`,
run the lint: it fails naming the file and telling the developer that the catalogue is owned by
core; revert: it passes. Add a new file to the catalogue directory: it fails.

**Acceptance Scenarios**:

1. **Given** `factory init --ui web --stack react`, **When** it finishes, **Then** the product has
   every catalogue item of core in `web/src/components/ui/` and a lock with the hash of each file
   and the core commit.
2. **Given** a product, **When** a catalogue file is changed, removed or added, **Then** the lint
   fails and names the file.
3. **Given** a product pull request, **When** it changes a catalogue file or the lock (even both
   consistently), **Then** product CI fails against the merge base, unless the head branch is a
   `sync/` branch (catalogue updates from core, ADR-0021) or a release from `develop` into
   `main` (which carries changes already checked on their way into `develop`).
4. **Given** core, **When** a catalogue item is added or changed, **Then** the registry manifest
   validates, Template smoke builds a product with it, and its tests pass.

---

### User Story 2 - Product code can use only the catalogue and the organisation tokens (Priority: P1)

A developer or an agent builds a feature screen. Lint rejects primitives, motion, icon sets and
other UI libraries imported outside the catalogue, raw interactive HTML elements where a catalogue
component exists, and any token or colour outside the organisation tokens.

**Why this priority**: Uniformity is enforced by checks (ADR-0010), not by review alone.

**Independent Test**: The lint-rule test proves each rule fires on a seeded snippet in a feature
and does not fire inside the catalogue.

**Acceptance Scenarios**:

1. **Given** a feature file, **When** it imports `@base-ui/react`, `radix-ui`, `motion/react`, an
   icon set other than the catalogue's or another UI library, **Then** lint fails.
2. **Given** a feature file, **When** it renders a raw `<button>`, `<input>`, `<select>`,
   `<textarea>` or `<dialog>`, **Then** lint fails and names the catalogue component to use.
3. **Given** the catalogue directory, **When** lint runs, **Then** these rules do not apply there.
4. **Given** a product, **When** tokens are exported, **Then** they come only from the managed
   organisation `DESIGN.md` and its managed token sidecar; a product `DESIGN.md` is not read.

---

### User Story 3 - The maintainer chooses the visual style from real screens (Priority: P1)

Before the style is frozen, the maintainer sees the same formula-maker screen in three styles and
two fonts, in light and dark mode, and chooses one.

**Why this priority**: The style is hard to change once three products use it; aesthetics matter
most to the maintainer.

**Independent Test**: The spec directory holds 12 screenshots and the recorded choice; the
catalogue and tokens in this pull request implement the chosen style and font.

**Acceptance Scenarios**:

1. **Given** the spike, **When** it is reviewed, **Then** each variant shows the same data table,
   form, dialog and toast, at the same size, in light and dark mode.
2. **Given** the maintainer's choice, **When** the catalogue is built, **Then** `components.json`,
   the tokens and the font match it, and the spec records the choice and the reason.

---

### User Story 4 - Dark mode and motion are part of the standard (Priority: P2)

Every catalogue component works in light and dark mode and uses the motion tokens; users who
prefer reduced motion see no movement except opacity.

**Independent Test**: End-to-end tests render the catalogue showcase in both modes with an axe
scan each, and once with reduced motion.

**Acceptance Scenarios**:

1. **Given** the reference screen, **When** e2e runs in light and in dark mode, **Then** axe
   reports no WCAG 2.1 A/AA violation in either.
2. **Given** reduced motion, **When** a dialog or toast opens, **Then** no transform animation
   runs.
3. **Given** the app shell, **When** the user switches the mode, **Then** the choice applies and
   persists for the session.

---

### User Story 5 - Agents build UI from the catalogue (Priority: P2)

An agent asked to build a screen in a `react` product reads the catalogue index first, composes
catalogue components, and never creates a primitive or a token.

**Independent Test**: Evals of `af-ui` (Polish and English) on a product made by init: the agent
uses only catalogue components; asked for a component the catalogue lacks, it stops and proposes
a core change instead of creating one.

**Acceptance Scenarios**:

1. **Given** a request for a form screen, **When** the agent builds it, **Then** it uses catalogue
   components and lint passes.
2. **Given** a request that needs a missing component (for example a date picker), **When** the
   agent handles it, **Then** it does not write a new primitive in the product; it reports the gap
   and drafts the request to core.

---

### User Story 6 - Tokens are ready for design tools later (Priority: P3)

Core CI exports the organisation tokens in the DTCG format as an artefact, with names that match
shadcn's semantic names.

**Independent Test**: The CI artefact parses as DTCG and contains every colour, typography, radius,
spacing and motion token in light and dark.

### Edge Cases

- A product made before this feature (template components owned by the product): not migrated
  automatically; documented (product sync, F2.3).
- A catalogue file with Windows line endings or a changed mode: the hash covers bytes; a mode
  change is not a content change (documented).
- `npm run tokens` in a product: still exports only from the managed files.
- The spike's losing variants: removed after the choice; only screenshots stay.
- An icon needed that the catalogue's icon set lacks: same rule as a missing component (core
  change).
- Reduced motion and dark mode combined: both covered by the e2e matrix.

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: Core MUST keep the catalogue in shadcn registry format under the `react` stack, each
  item with its files, dependencies and a one-line description, validated in core CI.
- **FR-002**: `factory init` MUST copy every catalogue item into `web/src/components/ui/` (and
  supporting files to their targets) as managed files and write a lock with the catalogue version
  and each file's SHA-256.
- **FR-003**: The product's lint MUST fail when a catalogue file differs from, is missing from or
  is not in the lock; product CI MUST fail a pull request that changes a catalogue file or the
  lock compared with its merge base, unless its head branch is a `sync/` branch or it is a
  release from `develop` into `main`.
- **FR-004**: The product's lint MUST reject, outside the catalogue directory: imports of
  primitives, `motion`, icon sets other than the catalogue's, and other UI libraries; raw
  interactive HTML elements that have a catalogue component; and every existing token rule stays.
- **FR-005**: The organisation `DESIGN.md` v1 MUST define colours in OKLCH with shadcn semantic
  names, a typography scale for dense applications, one radius scale and spacing; a managed token
  sidecar MUST hold dark-mode values and the six motion tokens (three durations, three curves)
  until `@google/design.md` releases them; the stack MUST export both to the theme.
- **FR-006**: Products MUST NOT have their own tokens: init writes no product `DESIGN.md`; the token
  export reads only managed files.
- **FR-007**: The catalogue v0 MUST contain the components listed in the clarifications on Base
  UI in the chosen style and font, each working in light and dark mode, using only the motion
  tokens, and honouring reduced motion.
- **FR-008**: The spike MUST produce 12 screenshots as specified, and the spec MUST record the
  maintainer's choice before the catalogue is frozen.
- **FR-009**: The reference slice and e2e MUST render the catalogue in light and dark mode with an
  axe scan each, and once with reduced motion.
- **FR-010**: A skill `af-ui` (stack `react`) MUST tell agents to search the catalogue index first,
  compose, use only tokens, never create primitives, icons or tokens in a product, and report a
  missing component as a core request; it MUST have evals in Polish and English.
- **FR-011**: Core CI MUST publish the organisation tokens as a DTCG artefact with shadcn-compatible
  names.
- **FR-012**: Pins MUST be updated from the vault research (Base UI, `cn`, fonts, style names;
  `motion` with the first catalogue component that uses it), with version, commit and date in
  `docs/tech.md`, and the licence gate MUST pass.
- **FR-013**: ADR-0031 and ADR-0032 (proposed) and FR-20 (proposed) MUST record the decisions;
  `docs/tech.md`, `docs/structure.md`, `AGENTS.md` and the stack sections MUST describe the
  catalogue, its ownership and the rules.

### Key Entities

- **Catalogue**: core-owned UI components in registry format, materialised in products.
- **Catalogue lock**: the catalogue version and the hash of each materialised file.
- **Organisation tokens**: `DESIGN.md` v1 plus the managed sidecar (dark mode, motion).
- **Spike**: three style variants of one screen, screenshots and the recorded choice.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: In a fresh product, 100% of seeded catalogue changes (edit, delete, add) fail the lint,
  100% of pull requests changing the catalogue or the lock outside a `sync/` branch (and outside a
  release from `develop` into `main`) fail CI, and an unchanged product passes.
- **SC-002**: Each new lint rule has a test that proves it fires in a feature and not in the
  catalogue.
- **SC-003**: The reference screen passes axe with zero violations in light and in dark mode.
- **SC-004**: The maintainer chose the style and the font from the 12 screenshots before the
  catalogue was frozen.
- **SC-005**: In the `af-ui` evals, 100% of runs build the requested screen from catalogue
  components only, and 100% of "missing component" runs stop with a core request.
- **SC-006**: Every check in `AGENTS.md`, Init smoke and Template smoke pass.

## Assumptions

- Products are private repositories on GitHub Free; CI on Linux x64; Node 26.
- The pilot products are internal business applications in "Operate" mode (dense data, forms,
  tables).
- shadcn CLI 4.23.1 is used in core only (authoring), never in products' CI.
- Product sync of managed files (F2.3) will reuse the lock; until then init is the only channel.
- Out of scope: blocks and the UX standard (#63), the review axis and gates (#61), Figma (F2.2),
  View Transitions, a corporate brandbook.

## Sources *(mandatory)*

| Source | Reference | Used for |
|---|---|---|
| #62, #63, #61 | issues, 2026-11-30 | scope and the split |
| FR-11, FR-13 | `docs/requirements/requirements.md` | init, stack `react` |
| ADR-0010, ADR-0021, ADR-0022, ADR-0024, ADR-0026 | `docs/adr/` | gates by checks, one channel, managed files, stack structure and tokens, skill scope |
| Vault review "Katalog komponentów UI, estetyka 2026 i Figma 2026-11-30" | research-agent, 2026-11-30 | distribution models, Base UI, styles, motion tokens, aesthetics, Figma |
| https://github.com/shadcn-ui/ui | CLI 4.23.1, `d24297f0208925d2a5efafbb29c3f293a9eb368f`, 2026-11-25 | registry format, styles, Base UI base |
| https://github.com/mui/base-ui | 1.9.0, `ad7ecda5`, 2026-10-09 | primitives |
| https://github.com/motiondivision/motion | 14.14.0, `f95ab9418d9524b906c8681994b95d15cb03d5fc`, 2026-11-13 | motion inside the catalogue |
| https://github.com/cosscom/ui | `106c20b6`, 2026-11-26 | spike variant, source of variants |
| https://github.com/google-labs-code/design.md | npm 0.4.0, 2026-07-27 | token format and export |
| `@fontsource-variable/geist` | npm 5.3.0, 2026-07-19, fontsource/font-files `02b28c06`; vault note "fontsource-geist" (research-agent, 2026-11-30) | the organisation font |
| https://github.com/actions/upload-artifact | v7.0.2, `cf430e030ddbb5b0abf93d22962f4752f3646cd9`, 2026-10-07; vault note "actions-upload-artifact" (research-agent, 2026-11-30) | DTCG artefact in core CI |
