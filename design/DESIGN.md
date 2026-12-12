---
version: alpha
name: AI Factory organisation design system
description: Organisation tokens v1 for every AI Factory application (light values; dark mode and motion in design/tokens/, ADR-0032).
colors:
  background: "oklch(1 0 0)"
  foreground: "oklch(0.145 0 0)"
  card: "oklch(1 0 0)"
  card-foreground: "oklch(0.145 0 0)"
  popover: "oklch(1 0 0)"
  popover-foreground: "oklch(0.145 0 0)"
  primary: "oklch(0.488 0.243 264.376)"
  primary-foreground: "oklch(0.985 0 0)"
  secondary: "oklch(0.97 0 0)"
  secondary-foreground: "oklch(0.205 0 0)"
  muted: "oklch(0.97 0 0)"
  muted-foreground: "oklch(0.517 0 0)"
  accent: "oklch(0.97 0 0)"
  accent-foreground: "oklch(0.205 0 0)"
  destructive: "oklch(0.505 0.213 27.518)"
  success: "oklch(0.527 0.154 150.069)"
  warning: "oklch(0.555 0.163 48.998)"
  info: "oklch(0.546 0.245 262.881)"
  border: "oklch(0.922 0 0)"
  input: "oklch(0.922 0 0)"
  ring: "oklch(0.488 0.243 264.376)"
  chart-1: "oklch(0.87 0 0)"
  chart-2: "oklch(0.556 0 0)"
  chart-3: "oklch(0.439 0 0)"
  chart-4: "oklch(0.371 0 0)"
  chart-5: "oklch(0.269 0 0)"
  sidebar: "oklch(0.985 0 0)"
  sidebar-foreground: "oklch(0.145 0 0)"
  sidebar-primary: "oklch(0.488 0.243 264.376)"
  sidebar-primary-foreground: "oklch(0.985 0 0)"
  sidebar-accent: "oklch(0.97 0 0)"
  sidebar-accent-foreground: "oklch(0.205 0 0)"
  sidebar-border: "oklch(0.922 0 0)"
  sidebar-ring: "oklch(0.6 0 0)"
typography:
  xs:
    fontFamily: Geist Variable
    fontSize: 12px
    fontWeight: 400
    lineHeight: 16px
  sm:
    fontFamily: Geist Variable
    fontSize: 13px
    fontWeight: 400
    lineHeight: 18px
  base:
    fontFamily: Geist Variable
    fontSize: 16px
    fontWeight: 400
    lineHeight: 24px
  xl:
    fontFamily: Geist Variable
    fontSize: 20px
    fontWeight: 600
    lineHeight: 28px
  2xl:
    fontFamily: Geist Variable
    fontSize: 24px
    fontWeight: 600
    lineHeight: 32px
  3xl:
    fontFamily: Geist Variable
    fontSize: 30px
    fontWeight: 600
    lineHeight: 36px
rounded:
  sm: 6px
  md: 8px
  lg: 10px
  xl: 14px
  2xl: 18px
  3xl: 22px
  4xl: 26px
spacing:
  "1": 4px
  "2": 8px
  "3": 12px
  "4": 16px
  "6": 24px
  "8": 32px
components:
  page:
    backgroundColor: "{colors.background}"
    textColor: "{colors.foreground}"
  button-primary:
    backgroundColor: "{colors.primary}"
    textColor: "{colors.primary-foreground}"
    rounded: "{rounded.2xl}"
    height: 32px
  button-secondary:
    backgroundColor: "{colors.secondary}"
    textColor: "{colors.secondary-foreground}"
    rounded: "{rounded.2xl}"
    height: 32px
  card:
    backgroundColor: "{colors.card}"
    textColor: "{colors.card-foreground}"
    rounded: "{rounded.4xl}"
  popover:
    backgroundColor: "{colors.popover}"
    textColor: "{colors.popover-foreground}"
    rounded: "{rounded.2xl}"
  muted-surface:
    backgroundColor: "{colors.muted}"
    textColor: "{colors.muted-foreground}"
  list-item-hover:
    backgroundColor: "{colors.accent}"
    textColor: "{colors.accent-foreground}"
  input-field:
    backgroundColor: "{colors.input}"
    rounded: "{rounded.2xl}"
    height: 32px
  divider:
    backgroundColor: "{colors.border}"
    height: 1px
  focus-ring:
    backgroundColor: "{colors.ring}"
    width: 3px
  status-destructive:
    backgroundColor: "{colors.background}"
    textColor: "{colors.destructive}"
  status-success:
    backgroundColor: "{colors.background}"
    textColor: "{colors.success}"
  status-warning:
    backgroundColor: "{colors.background}"
    textColor: "{colors.warning}"
  status-info:
    backgroundColor: "{colors.background}"
    textColor: "{colors.info}"
  chart-series-1:
    backgroundColor: "{colors.chart-1}"
  chart-series-2:
    backgroundColor: "{colors.chart-2}"
  chart-series-3:
    backgroundColor: "{colors.chart-3}"
  chart-series-4:
    backgroundColor: "{colors.chart-4}"
  chart-series-5:
    backgroundColor: "{colors.chart-5}"
  sidebar:
    backgroundColor: "{colors.sidebar}"
    textColor: "{colors.sidebar-foreground}"
  sidebar-item-active:
    backgroundColor: "{colors.sidebar-accent}"
    textColor: "{colors.sidebar-accent-foreground}"
  sidebar-brand:
    backgroundColor: "{colors.sidebar-primary}"
    textColor: "{colors.sidebar-primary-foreground}"
  sidebar-divider:
    backgroundColor: "{colors.sidebar-border}"
    height: 1px
  sidebar-focus-ring:
    backgroundColor: "{colors.sidebar-ring}"
    width: 3px
---

# AI Factory organisation design system

## Overview
One visual identity for every AI Factory application (FR-20, ADR-0031, ADR-0032):
internal business applications in "Operate" mode – dense data, forms and tables – that
are calm, current and accessible (WCAG 2.1 AA). Components come from the core catalogue
(shadcn/ui on Base UI, style `base-rhea`); these tokens are their only source of colour,
type, radius, spacing and motion. Products have no tokens of their own: they receive this
file and the sidecars as `.factory/design/` (managed by ai-factory-core) and generate
`web/src/styles/tokens.css` with `npm run tokens`. The base is neutral grey with one blue
primary and carries no brand: a corporate brandbook later replaces token values here, with no
change in products.

## Colors
OKLCH, light mode here; dark mode in `tokens/dark.tokens.json` with the same names.
Names are shadcn/ui's semantic names, so catalogue components and shadcn Figma kits map
one to one.

- **Background, card, popover and their foregrounds:** white surfaces and near-black text.
- **Primary (blue `#1447e6`, the same value in light and dark mode):** the one interaction
  colour, and only where the user is: a fill with white text – the primary button, a selected
  checkbox, radio or switch, the default badge, the current stage, the logo in the
  sidebar (`sidebar-primary`). Never text, a link, a thin line or a dot: on the dark background
  the blue is 2.90:1, so links and text stay in the text colour.
- **Secondary, muted, accent (light grey):** quiet surfaces, hover and selected states.
  `muted-foreground` is darkened from the shadcn default to keep 4.5:1 on `muted`.
- **Destructive, success, warning, info:** status roles for text, icons and tinted
  backgrounds; each keeps 4.5:1 as text on the background, and `destructive` also on
  the translucent surfaces of the catalogue (invalid fields, destructive badges and
  buttons), which is why it is darker than shadcn's default. Colour is never the only
  carrier of meaning: a status also has a label or an icon.
- **The colour budget (ADR-0113):** colour goes to three things only. *Exceptions* – `destructive`
  (blocked, failing, conflict, priorities P0 and P1) and `warning` (awaits a decision, needs
  clarification) – are the only states with a tinted background: the tone at 10 % (light) or
  16 % (dark) over the surface, a border in the tone at 38 %, the dot in the tone and the text in
  `foreground`. *What is happening* (`info`: in progress, ready, running, open) and *what is
  settled* (`success`: done, merged, accepted) are a dot in an outline badge; planned, draft and
  retired states are a grey dot. *Where the user is* is the primary blue. Issue types are grey
  icons, told apart by their shape. A typical screen shows at most two hues besides grey.
- **Border, input:** low-contrast separators and filled control backgrounds; controls are
  identified by their fill and their label, not by a border.
- **Ring:** the focus indicator, at least 3:1 against the background: the primary blue in
  light mode, grey in dark mode, where the blue is below 3:1. The sidebar keeps its own grey
  `sidebar-ring` in both modes.
- **Chart 1–5:** a neutral ramp for charts; series that need hues come with the chart
  component. The catalogue's `chart` (recharts) takes its colours only from the tokens through
  its config; the `sparkline` block is one `muted-foreground` line without axes, grid, tooltip
  or motion (a value between two gaps a small dot), hidden from screen readers, beside a value
  that says it in words (E8, E10). The `progress` bar is grey: progress is information, not
  where the user is.
- **Sidebar:** the navigation surface, slightly dimmed against the content.

## Typography
Geist (variable, OFL-1.1, self-hosted from `@fontsource-variable/geist`), the system
monospace stack for codes and IDs. A dense scale for Operate applications: 12 / 13 / 16 /
20 / 24 / 30 px (`xs`, `sm`, `base`, `xl`, `2xl`, `3xl`). `sm` (13 px, 18 px line) is the
body, control and table size; `base` is for card and dialog titles and for inputs on
small screens; no other sizes exist. Numbers in columns, totals and amounts use tabular
figures (`tabular-nums`).

## Layout
A 4 px base unit (`spacing.1`); every spacing step is a multiple of it, matching
Tailwind's numeric scale. Changing the unit changes the density of every application.

## Elevation & Depth
Hierarchy comes from tonal surfaces and quiet separators; shadows only on floating layers
(popover, menu, dialog, toast).

## Shapes
One radius scale from 6 to 26 px; controls and menus use `2xl` (18 px, rounded "pill"
controls of the rhea style), cards and dialogs `4xl`. No arbitrary radii.

## Components
The catalogue in `stacks/react/catalogue/` (core) is the only component source; the
entries above record the tokens its main parts use, so the lint of this file checks
their contrast.

## Do's and Don'ts
- Do use only these tokens through theme classes; never raw colours, arbitrary values or
  sizes outside the scale (enforced by the stack's lint).
- Do keep text contrast at least 4.5:1 and the focus ring at least 3:1 in both modes
  (checked by the stack's token tests).
- Do animate only transform and opacity, with the motion tokens; respect reduced motion. The
  exceptions are the sidebar's width when it collapses and the toast stack's height when it
  expands (ADR-0036).
- Don't add product tokens: a missing colour or status is a change here, for every
  application.

## Aesthetic rules
The visual identity as ten checkable rules (spec 063, ADR-0036). Each names the catalogue
part that implements it and how it is checked; `unit:` and `e2e:` name a test of the stack
template by file and title, `review (ui)` the UI review (axis `ui` of `af-code-review`). Paths are
those of a product (`web/…`).

### E1 Semantic tokens only
**Rule:** Product code MUST take every colour from the semantic tokens through theme classes; it MUST NOT use colour literals, palette classes outside the tokens or inline styles.
**Implemented by:** `web/src/styles/tokens.css`, the catalogue components.
**Checked by:** unit: web/eslint.rules.test.ts › a colour literal; unit: web/eslint.rules.test.ts › a colour class that is not a token; unit: web/eslint.rules.test.ts › an inline style

### E2 Dark mode is a peer
**Rule:** Every colour token MUST have a dark value, and every screen MUST pass the accessibility scan in light and in dark mode.
**Implemented by:** `tokens/dark.tokens.json`, the theme provider and mode toggle.
**Checked by:** unit: web/tokens.rules.test.ts › rejects a colour without a dark value; e2e: web/e2e/catalogue.spec.ts › every catalogue component and block passes axe in each state

### E3 One typeface, tabular figures
**Rule:** Text MUST use Geist from the type scale only; numbers in columns, totals and amounts MUST use tabular figures and align to the end.
**Implemented by:** the type scale above; `numberColumn` of the data-table block.
**Checked by:** e2e: web/e2e/tasks.spec.ts › numbers are end-aligned with tabular figures (E3, UX-TABLE-03); unit: web/eslint.rules.test.ts › an arbitrary Tailwind value

### E4 Operate density
**Rule:** Screens MUST use the 13 px body size and the 4 px spacing unit; a page MUST keep its content within the page container widths of the page block.
**Implemented by:** `PageContainer`, `PageHeader` and `PageSection` of the page block.
**Checked by:** review (ui)

### E5 One radius scale
**Rule:** Shapes MUST use the radius scale above; product code MUST NOT set arbitrary radii.
**Implemented by:** the catalogue components.
**Checked by:** unit: web/eslint.rules.test.ts › an arbitrary Tailwind value

### E6 Tonal layers, shadows only when floating
**Rule:** Product surfaces MUST be separated by tone and quiet borders; shadows MUST appear only on floating layers drawn by the catalogue (menus, popovers, dialogs, toasts, the bulk action bar).
**Implemented by:** the catalogue components and blocks.
**Checked by:** unit: web/eslint.rules.test.ts › allows shadows only in the catalogue (aesthetic rule E6); review (ui)

### E7 One icon set
**Rule:** Icons MUST come from `lucide-react`, at the sizes the catalogue gives them; an icon-only control MUST have an accessible name.
**Implemented by:** the catalogue components; the `aria-label` of icon buttons in the blocks.
**Checked by:** unit: web/eslint.rules.test.ts › another icon set; unit: web/eslint.rules.test.ts › rejects an icon-only button without an accessible name (E7); e2e: web/e2e/catalogue.spec.ts › every catalogue component and block passes axe in each state; review (ui)

### E8 Purposeful motion
**Rule:** State changes MUST use the motion tokens; surfaces, rows and page changes MUST move on the organisation springs inside the catalogue only; only transform and opacity MUST animate, except the sidebar's width and the toast stack's height; with reduced motion nothing MUST move, scale or slide; every interactive element MUST show a visible focus indicator.
**Implemented by:** `tokens/motion.tokens.json`, `web/src/styles/motion.ts`, `MotionProvider`, the motion patches of dialog, alert dialog and sheet.
**Checked by:** e2e: web/e2e/motion.spec.ts › the dialog, the alert dialog, the sheet and the rows move in; e2e: web/e2e/motion.spec.ts › the dialog, the alert dialog, the sheet and the rows appear without moving; e2e: web/e2e/motion.spec.ts › the dialog, the alert dialog and the sheet close without moving; e2e: web/e2e/shell.spec.ts › keyboard focus is visible on every stop of the tasks page; unit: web/bundle.rules.test.ts › fails when the full motion component is bundled; review (ui)

### E9 Subdued navigation
**Rule:** The sidebar MUST sit behind the content surface (app shell variant inset) in the sidebar tokens; the content, not the navigation, MUST carry the emphasis.
**Implemented by:** `AppShell` of the app-shell block.
**Checked by:** review (ui)

### E10 One accent per screen
**Rule:** A screen MUST have at most one primary action in the primary colour, and the primary colour MUST NOT colour text or links; status colours MUST carry meaning only together with a label, and only an exception (destructive, warning) MAY have a tinted background.
**Implemented by:** `PageHeader` (one action slot), `StatusBadge`, `PriorityBadge`, `TypeIcon` and `statusColumn` of the data-table block; the grey `sparkline` block.
**Checked by:** unit: web/src/components/blocks/data-table/data-table.test.tsx › shows a status with its label, never by colour alone; unit: web/src/components/blocks/data-table/badges.test.tsx › tints only an exception (aesthetic rule E10); unit: web/eslint.rules.test.ts › rejects a status shown by colour alone (E10); unit: web/eslint.rules.test.ts › rejects the primary colour on text (E10); review (ui)
