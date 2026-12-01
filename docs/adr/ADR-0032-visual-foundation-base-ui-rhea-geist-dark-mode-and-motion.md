---
status: accepted
date: 2026-11-30
decision-date: 2026-12-01
deciders: Adam Dąbkowski
supersedes:
superseded-by:
---
# ADR-0032 Visual foundation – Base UI, shadcn style rhea at 13 px, Geist, dark mode and motion tokens

## Context and Problem Statement
The catalogue of ADR-0031 needs a primitive base, a style, a font, colour modes and a
motion standard before three pilot products depend on it; changing any of them later
means migrating every application. AI Factory applications are internal business
applications in "Operate" mode: dense tables and forms. The corporate brandbook is
unknown.

## Decision Drivers
- Aesthetics in line with 2026, chosen from real screens, not descriptions.
- Density for data entry without small, hard-to-read text.
- A maintained base with the widest shadcn coverage.
- Accessibility (WCAG 2.1 AA) in every mode; respect for reduced motion.
- A brandbook later swaps token values only.

## Considered Options
- Primitives: Base UI; Radix; React Aria.
- Style (visual spike): shadcn `mira`; shadcn `rhea`; coss ui.
- Font (visual spike): Inter; Geist.

## Decision Outcome
- **Primitives: Base UI** (`@base-ui/react` 1.9.0), shadcn's default base since
  2026-07-02; some new shadcn components exist only for it (Toast).
- **Style: shadcn `rhea`** (`components.json` `style: base-rhea`), chosen by the
  maintainer from twelve screenshots of the same formula-maker screen
  (`specs/062-design-system-foundation/spike/`), **with slightly smaller text**: the
  token `--text-sm` is 13 px (18 px line), controls stay 32 px. Type scale 12 / 13 /
  16 / 20 / 24 / 30 px, base 13. `mira` (12 px control text) was too small, coss ui has
  another component API and no shadcn CLI upgrade path.
- **Font: Geist** (`@fontsource-variable/geist` 5.3.0, OFL-1.1, self-hosted), tabular
  figures for numbers; the licence gate accepts OFL-1.1 for font packages only.
- **Colours:** OKLCH with shadcn's semantic names, a neutral base (no brand hue), status
  roles `destructive`, `success`, `warning`, `info`; three values darkened from shadcn's
  defaults for contrast (`muted-foreground`, `ring`, and `destructive` after the `af-ui`
  evals). A token test checks 4.5:1 for every text pair (also on the catalogue's
  translucent surfaces) and 3:1 for the focus ring in both modes.
- **Dark mode in v1:** light values in `DESIGN.md`, dark values in the DTCG sidecar
  `design/tokens/dark.tokens.json` with the same names (the generator rejects a
  mismatch); the class `dark` on `<html>`, the system preference by default, an explicit
  choice kept for the session (`ThemeProvider`, `ModeToggle`); every end-to-end test runs
  in both modes and ends with an axe scan (the motion tests first measure transforms);
  the catalogue showcase (`/#catalogue`) scans every component state.
- **Motion:** CSS by default with tokens in `design/tokens/motion.tokens.json` – three
  durations (`instant` 100 ms, `fast` 150 ms, `surface` 200 ms) and three curves
  (`standard`, `enter`, `exit`), as Tailwind utilities `duration-*` and `ease-*`;
  catalogue components use only these (their literal values are replaced when authored).
  Only transform and opacity animate; with reduced motion nothing moves, scales or
  rotates (an end-to-end test proves it, with a positive control). The `motion` library
  is allowed only inside the catalogue and none of the v0 components needs it; View
  Transitions after the pilot.
- **Icons:** `lucide-react` only.
- `@google/design.md` 0.4.0 has no light and dark groups and no motion tokens (they
  exist only on its unreleased `main`): the sidecars move into `DESIGN.md` when a
  release has them.

### Consequences
- Good: one dense, current look tested in both modes; motion that is consistent and
  accessible by construction.
- Good: the brandbook changes `DESIGN.md` and the sidecars only.
- Bad: rhea's rounded controls are a distinct look; changing the style later is a
  migration of every product.
- Bad: the 13 px text deviates from rhea's default 14 px; upstream screenshots of the
  style no longer match exactly.
- Bad: the npm Geist build (5.3.0, 2026-07-19) packages the Google Fonts release of
  Geist, older than upstream v1.9.2.

### Confirmation
- `specs/062-design-system-foundation/spike/` and the spec's Clarifications (the choice).
- `tokens.rules.test.ts` (generation, parity, contrast), `e2e/tasks.spec.ts` (light,
  dark, axe, reduced motion, mode toggle) and `e2e/catalogue.spec.ts` (every catalogue
  component and state, axe in both modes) in the stack template.
- `stacks/react/catalogue/postprocess.py --check` in the generator tests.

## Pros and Cons of the Options

### Primitives
- Base UI – Good: shadcn default, Base-UI-only components, active. Bad: newer than Radix.
- Radix – Good: mature, already used. Bad: no longer shadcn's default.
- React Aria – Good: best date and number i18n. Bad: smaller shadcn ecosystem.

### Style
- `mira` – Good: densest. Bad: 12 px control text, 10 px badges.
- `rhea` – Good: compact, current, shadcn-native. Bad: pill-shaped controls.
- coss ui – Good: refined details. Bad: different API, no CLI upgrade path, least dense.

### Font
- Inter – Good: proven at small sizes, already pinned. Bad: ubiquitous look.
- Geist – Good: distinctive, current. Bad: npm build older than upstream.

## More Information
- Accepted by the maintainer on 2026-12-01 after the implementation merged in #64
  (issue #62); style and font chosen from the spike screenshots.
- Issue #62, spec `specs/062-design-system-foundation/` (Clarifications of 2026-11-30);
  vault research "Katalog komponentów UI, estetyka 2026 i Figma 2026-11-30" and
  "fontsource-geist" (research-agent, 2026-11-30).
- https://github.com/mui/base-ui 1.9.0 `ad7ecda5`, 2026-10-09; https://github.com/shadcn-ui/ui
  CLI 4.23.1 `d24297f0`, 2026-11-25; https://github.com/cosscom/ui `106c20b6`, 2026-11-26;
  `@fontsource-variable/geist` 5.3.0 (fontsource/font-files `02b28c06`, 2026-07-18);
  DTCG format 2025.10.
