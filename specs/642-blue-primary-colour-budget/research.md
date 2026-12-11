# Research: Blue primary and exception-only status tints (#642)

All values below were computed with the stack's own `scripts/tokens.mjs` (`parseOklch`, `over`, `contrast`) in a
scratch product made by `factory init` from this branch's base, against today's tokens.

## R1 The primary value and its foreground

- **Decision**: `primary` = `sidebar-primary` = `oklch(0.488 0.243 264.376)` in both modes; `primary-foreground` =
  `sidebar-primary-foreground` = `oklch(0.985 0 0)` in both modes.
- **Rationale**: the maintainer's value (#642). The near-white `0.985` is the white every foreground of the tokens
  uses today (light `primary-foreground`, dark `sidebar-primary-foreground`); on the blue it gives **6.54:1**
  (pure white 6.82:1). Dark `primary-foreground` was `oklch(0.205 0 0)` (dark text on the light-grey dark primary)
  and must become white, or the button text would be 2.4:1.
- **Alternatives considered**: `oklch(1 0 0)` (6.82:1) – a second "white" in the tokens for 0.3 of contrast;
  rejected for consistency.

## R2 The focus ring

- **Decision**: light `ring` = the primary value (6.82:1 on background and card); dark `ring` stays
  `oklch(0.556 0 0)` (4.18:1). `sidebar-ring` stays `oklch(0.6 0 0)` / its dark value in both modes.
- **Rationale**: #642; the blue is 2.90:1 on the dark background and 2.63:1 on the dark card, below the 3:1 a focus
  indicator needs. The sidebar keeps its ring because "navigation stays exactly as today".
- **Alternatives considered**: a lighter dark-mode blue for the ring – rejected by the maintainer (one value of the
  blue).

## R3 The exception tint

- **Decision**: tone at 10 % (light) / 16 % (dark) over the surface, border in the tone at 38 %, the dot in the
  tone, the label in `foreground`; only for `destructive` and `warning`. In Tailwind: `bg-<tone>/10
  dark:bg-<tone>/16 border-<tone>/38 text-foreground` on the outline badge; the catalogue's `cn` merges the
  conflicting border and text classes.
- **Measured** (text on tint ≥ 4.5, dot on tint ≥ 3):

  | Mode | Tone / surface | Text on tint | Dot on tint |
  |---|---|---|---|
  | light | destructive / background, card | 16.43 | 5.33 |
  | light | warning / background, card | 17.22 | 4.39 |
  | dark | destructive / background | 15.72 | 5.67 |
  | dark | destructive / card | 13.75 | 4.96 |
  | dark | warning / background | 14.22 | 8.65 |
  | dark | warning / card | 12.24 | 7.44 |

- **Rationale**: the review's recipe; every pair passes with margin. The 38 % border is decoration (the label and
  the dot carry the meaning), so it is not a contrast pair.
- **Alternatives considered**: the badge's existing `destructive` variant (`text-destructive`, no border, no
  warning variant) – rejected: the text would be in the tone, and warning has no variant.

## R4 Tinted badge: automatic or opt-in

- **Decision**: automatic from the tone (the maintainer, 2026-12-11). `StatusBadge`'s props do not change.
- **Rationale**: the colour budget is a rule of the organisation; a prop would let a screen break it and would leave
  products on the old look until they edit code.

## R5 Priority badge and type icon

- **Decision**: both live in the data-table block beside `StatusBadge` (`blocks/data-table/columns.tsx`, exported
  from its index): `PriorityBadge({ priority })` for `"P0" | "P1" | "P2" | "P3"`; `TypeIcon({ type, label })` for
  `"epic" | "story" | "task" | "bug"` with lucide `LayersIcon`, `BookmarkIcon`, `SquareCheckIcon`, `BugIcon`, size 3
  (12 px, the badge icon size), `text-muted-foreground`, `role="img"` and `aria-label={label}`.
- **Rationale**: the status parts already live there and reach every product with the block; a block file needs no
  new registry item, and the caller names the type in its own language, so the catalogue carries no process
  vocabulary in its dictionaries. lucide 1.84.0 (pinned) has all four icons.
- **Alternatives considered**: a new `ui/` component – needs a registry item and a dictionary or a prop anyway;
  icons in the type's colour – rejected by the maintainer (grey icons).

## R6 Primary as a text colour

- **Decision**: `ui/button.tsx` and `ui/badge.tsx` `link` variants: `text-primary` → `text-foreground`;
  `ui/empty.tsx` and `ui/field.tsx` link hover `[&>a:hover]:text-primary` → `[&>a:hover]:text-foreground`. These are
  CLI files, so the change goes into `postprocess.py` (a literal replacement it applies and `--check` verifies), not
  a hand edit that a CLI upgrade would lose. Dashboard: `lib/view.tsx` `INLINE_LINK_LOOK`, the collisions link of
  `OverviewPage.tsx` and the current-step icon of `BranchPage.tsx` move to `text-foreground`.
- **Rationale**: the blue is 2.90:1 on the dark background; "links stay in the text colour" (#642). The fills
  (`bg-primary` of button, badge, checkbox, radio, switch, avatar badge) stay: a fill with white content is the
  blue's one use.
- **Note**: a checked checkbox, radio or switch is a blue fill on the dark surface (2.90:1). Its white mark (6.54:1)
  carries the checked state, which the maintainer accepted ("fills with white text only").

## R7 State map of the dashboard

- **Decision**: `statusTone` in `dashboard/src/domain/dashboard.ts`, matched on the start of the lower-cased status:
  - destructive: `blocked`, `failure`, `failing`, `conflict`;
  - warning: `proposed`, `needs-clarification`;
  - info: `in-progress`, `in progress`, `in-review`, `in review`, `ready`, `open`, `running`;
  - success: `accepted`, `implemented`, `verified`, `done`, `merged`, `success`, `pass` (so `pass with remarks`);
  - neutral: everything else (`planned`, `draft`, `pending`, `rejected`, `superseded`, `deprecated`, …).
- **Rationale**: the state map of the review and #642; `rejected` neutral by the maintainer (2026-12-11). Every
  dashboard status goes through the shared `Status` / `StatusBadge`, so the tint follows without a page edit. The
  graph's legend (`lib/text/en.ts`, `pl.ts`) renames the warning and neutral entries.

## R8 Breaking change

- **Decision**: breaking (`feat!`), the maintainer 2026-12-11. ADR-0074 point 1, case 4: a product's own visual
  baselines change at sync and its CI fails until it takes new ones. Products take them from CI with
  `npm run e2e:accept -- <run id>` (`docs/runbooks/visual-baselines.md`); the showcase baselines come with core.

## R9 Baselines

- **Decision**: the catalogue showcase baselines (`stacks/react/template/e2e/__screenshots__/`) and the dashboard's
  (`dashboard/e2e/__screenshots__/`) are rendered in the pinned container (`npm run e2e:update`, emulated on this
  Apple-silicon host), reviewed and committed; if the next CI run reports a few-pixel difference, CI's images
  replace them (`e2e:accept`), which the coordinator does after the push.
