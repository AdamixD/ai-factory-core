---
status: accepted
date: 2026-12-11
decision-date: 2026-12-11
deciders: Adam Dąbkowski
supersedes:
superseded-by:
refines: ADR-0032, ADR-0036
---
# ADR-0113 The organisation tokens carry one blue primary in both modes and a colour budget

## Context and Problem Statement
ADR-0032 set the organisation tokens on a neutral base with "no brand hue yet": `primary` near-black in light mode
and light grey in dark mode. One hue was left over from shadcn's defaults: the dark `sidebar-primary`
`oklch(0.488 0.243 264.376)`, so the logo is near-black in light mode and blue in dark mode, the only hue of an
application and in one mode only. The status tones of ADR-0036 (E10) are dots in outline badges, and nothing says
which states may take colour: the core dashboard (ADR-0062) marks planned and draft work as `warning`, so half of
the roadmap is amber, and a blocker has the same weight as data.

The coordinator's dashboard visual review of 2026-12-11 proposed semantic colour; the maintainer judged the first,
rich variant over-coloured and accepted a restrained one the same day (#642). Which interaction colour do the
organisation tokens carry, and which states may be coloured?

## Decision Drivers
- One interaction colour, the same in both modes; the logo consistent (#642).
- WCAG 2.1 AA in both modes: 4.5:1 for text, 3:1 for non-text marks and the focus ring (E2, ADR-0032).
- Colour carries meaning, so it is spent only where it means something; a typical screen stays calm (E9, E10).
- No company or brand name in core; a brandbook may replace values later, in `design/` only (ADR-0032).
- Products follow without code changes: the tokens and catalogue parts change, not their interfaces.

## Considered Options
1. One blue primary `#1447e6` in both modes and a colour budget (tint for exceptions only).
2. Semantic colour everywhere: tinted pills for every moving state, coloured type tiles, a priority scale, blue
   links (the review's first variant).
3. A value from a corporate palette, with a lighter dark-mode step.
4. No accent: keep the neutral primary and only fix the status tones.

## Decision Outcome
Chosen option: "1", because it gives one interaction colour that the application already shows (the dark logo),
keeps the calm look and puts colour only where a person must act (the maintainer, 2026-12-11: the restrained
variant, with this blue as the main colour after trying the corporate palette).

| Element | Decision |
|---|---|
| `primary`, `sidebar-primary` | `oklch(0.488 0.243 264.376)` (`#1447e6`) in light and dark mode |
| `primary-foreground`, `sidebar-primary-foreground` | `oklch(0.985 0 0)` (white) in both modes: 6.54:1 on the blue |
| Use of the blue | a fill with white content only: the primary button, a selected checkbox, radio or switch, the default badge, the current stage, the logo; never text, a link, a thin line or a dot (on the dark background it is 2.90:1, on the dark card 2.63:1) |
| `ring` | the blue in light mode (6.82:1); `oklch(0.556 0 0)` in dark mode (4.18:1) |
| Navigation | unchanged: `sidebar-accent`, `sidebar-ring` and the active item stay as they are; only the logo takes the blue. The selected segment of a toggle group or a tab stays grey (the maintainer, 2026-12-11, after comparing it with a blue fill: the blue stays rare on a screen) |
| Links and text | the text colour; the catalogue's link variants and link hovers move from `text-primary` to `text-foreground` (through `postprocess.py`) |
| Colour budget | a tinted background only for an exception: `destructive` (blocked, failing, conflict, P0, P1) and `warning` (awaits decision, needs clarification): the tone at 10 % (light) / 16 % (dark) over the surface, a 38 % border, the dot in the tone, the text in `foreground`; `info` (happening now) and `success` (settled) stay a dot in an outline badge; everything else is neutral |
| Catalogue parts | `StatusBadge` tints its exception tones automatically (props unchanged); `PriorityBadge` (P0, P1 tinted without a dot; P2, P3 outline); `TypeIcon` (lucide Layers, Bookmark, SquareCheck, Bug in `muted-foreground`, named by the caller) |
| Unchanged | `info` (`#155dfc` / `#51a2ff`), `success`, `warning`, `destructive` and every other token; no token added |
| Brand | no company or brand name; a brandbook may replace the value later in `design/` only |

### Consequences
- Good: one interaction colour in both modes; the logo is consistent; exceptions stand out and nothing else does.
- Good: products follow at their sync with no code change; the parts' interfaces are additive.
- Bad: breaking for products under ADR-0074 (point 1, case 4): their own visual baselines change at the sync, so
  their CI fails until they take new baselines from CI (`docs/runbooks/visual-baselines.md`).
- Bad: in dark mode a checked checkbox, radio or switch is a blue fill at 2.90:1 against the background; its white
  mark (6.54:1) carries the state.
- Bad: `primary` (`#1447e6`) and `info` (`#155dfc`) are close in light mode (ΔE 5.8); the budget keeps them apart by
  use: `info` is only ever a dot, `primary` only a fill.
- Bad: a product that used `warning` for a state that is not an exception now shows a tint; the budget says the
  tone, not the badge, is to change.

### Confirmation
- `tokens.rules.test.ts` (stack `react`): 4.5:1 for `primary-foreground` on `primary` and for `foreground` on each
  exception tint over the background and the card, 3:1 for the ring and for each exception dot on its tint, in both
  modes.
- `blocks/data-table/badges.test.tsx`: the tones, the tint only for exceptions (rule E10), the priorities and the
  type icons.
- `postprocess.py --check` (generator tests): no `text-primary` link look left in the CLI files.
- e2e: the catalogue showcase and the dashboard pass axe and their retaken baselines in both modes.

## Pros and Cons of the Options

### 1. One blue primary and a colour budget (chosen)
- Good: calm, consistent, accessible in both modes with one value.
- Bad: the blue cannot be text or a mark in dark mode, so the ring and links stay grey there.

### 2. Semantic colour everywhere
- Good: every state is recognisable by colour.
- Bad: over-coloured (the maintainer, 2026-12-11); amber and blue lose their signal when they are everywhere.

### 3. A corporate palette value
- Good: closer to a future brandbook.
- Bad: brings a brand into core before a brandbook exists; the darker value is weak in dark mode and needs a second
  step; the maintainer chose the existing blue.

### 4. No accent
- Good: no contrast trade-off in dark mode.
- Bad: keeps the inconsistent logo and gives the user no colour for "where am I".

## More Information
- Refines ADR-0032 (the primary and ring values, the use of the primary) and ADR-0036 (rule E10: only exceptions are
  tinted, the primary never colours text); does not supersede them.
- Related: ADR-0031, ADR-0062, ADR-0074; FR-20, FR-23; #642 (T-99), #643 (T-100), #644 (T-101); spec
  `specs/642-blue-primary-colour-budget/`.
