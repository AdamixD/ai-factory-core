# Research: design system foundation (issue #62)

Pins and the comparison of distribution models, primitives, styles, motion, aesthetics and Figma
come from the vault review "Katalog komponentów UI, estetyka 2026 i Figma 2026-11-30"
(research-agent, 2026-11-30; every external fact there has a link, version or SHA and a date).
This file records what was checked by running the tools for the plan (2026-11-30, macOS arm64,
Node 26.13.0), in a scratch directory outside the repository.

## R1 shadcn CLI 4.23.1 with Base UI and the `mira` style

- `npx shadcn@4.23.1 init --help`: `--base base|radix|aria`, `--preset <name>`; `add` has
  `--dry-run`, `--diff`, `--view`, `--overwrite`, `--path`.
- Presets are style names: `nova, vega, maia, lyra, mira, luma, sera, rhea` (`base-mira` is
  rejected as a preset; it is the resulting `components.json` `style`).
- `init -t vite -b base -p mira` writes `components.json` with `"style": "base-mira"`,
  `"iconLibrary": "hugeicons"` (the preset's default; lucide is set explicitly), `registries: {}`;
  dependencies `@base-ui/react ^1.9.0`, `cn ^0.5.2`, `@fontsource-variable/inter ^5.3.0`,
  `shadcn ^4.23.1` (runtime: `shadcn/tailwind.css`), `tw-animate-css ^1.4.0`,
  `class-variance-authority ^0.7.1`.
- `add` of the v0 list (input, label, field, select, checkbox, textarea, table, dialog, toast,
  badge, card, dropdown-menu, tooltip, skeleton; button from init) succeeds and adds `separator`
  as a dependency of `field`: 16 files, 51,266 bytes. `tooltip` needs a `TooltipProvider` at the
  app root. `toast` exists for Base UI.
- Generated CSS: `@import "tailwindcss"`, `"tw-animate-css"`, `"shadcn/tailwind.css"`, the font
  package; `@custom-variant dark (&:is(.dark *))`; `@theme inline` maps `--color-*` to CSS
  variables; `:root { --primary: oklch(0.205 0 0); … --radius: 0.625rem }` and `.dark { … }`;
  a derived radius scale (`--radius-sm: calc(var(--radius) * 0.6)` …). Dialog and toast animate
  with `tw-animate-css` / data-attribute classes (no `motion` dependency).

**Decisions.** The catalogue is authored with the pinned CLI in a scratch product and copied into
core (procedure in `docs/tech.md`, as for the template lockfile). Icons stay lucide (one set,
already pinned). The token stylesheet adopts the shadcn structure (`:root`, `.dark`,
`@theme inline`), which gives dark mode by a class on `<html>`. `motion` is not needed by any v0
component: it is not added in this feature; the lint rule that confines it to the catalogue is.

## R2 `@google/design.md` 0.4.0 with OKLCH

- `lint` accepts `oklch(…)` colour values (0 errors).
- `export --format dtcg` and `--format css-tailwind` convert them to sRGB (`#171717`; DTCG
  `colorSpace: "srgb"` with `hex`): the OKLCH source is lost in the export.
- It has no light/dark groups and no motion tokens (vault review §3: only on its unreleased
  `main`).

**Decision.** `DESIGN.md` stays the canonical, agent-readable source for light values (OKLCH),
typography, radius, spacing and prose; two DTCG sidecars hold dark values and motion tokens.
A small generator in the stack (no new dependency: it parses the frontmatter with `yaml`, already
in the lockfile, and the sidecars as JSON) writes `src/styles/tokens.css` in the shadcn structure
with OKLCH preserved and a merged DTCG file for core CI's artefact. `designmd lint` still gates
`DESIGN.md`.

## R3 Licences

- Fonts: Inter and Geist are OFL-1.1 (vault review §4). The licence gate allows OFL-1.1 for
  runtime font packages only (new rule, evidence per package).
- `shadcn` (MIT), `@base-ui/react` (MIT), `cn` (MIT): permissive. The catalogue's source derives
  from shadcn/ui (MIT): its notice ships with the catalogue.

## R4 Change protection in products

Products have no `Generated files` check and any file in a product can be edited, so a lock
alone proves only consistency (lesson of the #61 plan review). A pull-request check against the
merge base (catalogue files and the lock unchanged unless the head is a `sync/` branch) is
deterministic; the lint check of files against the lock catches local drift before a push.
