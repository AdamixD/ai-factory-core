# Research: Delivery windows of 1 and 7 days

No `NEEDS CLARIFICATION` remained after the grilling; these are the design choices behind the plan.

## R1. Where the windows are computed

- **Decision**: keep ADR-0097 decision 1: the collector computes every window; add `("1", 1)` and
  `("7", 7)` to `WINDOWS` between `release` and `30`.
- **Rationale**: `delivery_window` already takes any day count; the order of `WINDOWS` is the document's
  order and the selector's order.
- **Alternatives considered**: computing short windows in the application from the fact records
  (ADR-0097 option 2, rejected there: two implementations of the definitions).

## R2. Schema version

- **Decision**: schema 2, the window `id` enum gains `"1"` and `"7"`, and the `windows` array's
  `minItems` and `maxItems` go from 3 to 5 (the collector always writes all five).
- **Rationale**: the maintainer's answer; an added enum value breaks no reader in a product, where the
  application and the collector arrive in one product sync (ADR-0074). The pull request carries
  `Not breaking: <reason>` for `check_breaking.py`.
- **Alternatives considered**: schema 3 (more work, no consumer benefits).

## R3. The rate per week

- **Decision**: `perWeek(count, seconds)` returns `null` when `seconds <= 7 × 86400`; the tiles already
  hide a `null` rate. A named constant `RATE_MIN_SECONDS` documents the rule.
- **Rationale**: decided by the window's length, so a fresh release window is covered too; at exactly
  7 days the rate equals the count and adds nothing.
- **Alternatives considered**: hiding by window id (misses the release window); `< 7 days` (shows a
  redundant "N per week" for 7 days).

## R4. The selector below 640 px

- **Decision**: render both controls and let CSS present one: the toggle group with `hidden sm:flex`,
  the catalogue `Select` (trigger, value, content, items) with `sm:hidden`. Both carry the accessible
  name "Window" and the same five options; `display: none` removes the hidden one from the
  accessibility tree.
- **Rationale**: no JavaScript breakpoint hook, no layout jump on first paint, both controls share one
  state (`selected`) and one handler. `sm` (640 px) is the Tailwind breakpoint the decision names; the
  catalogue's `useIsMobile` uses 768 px, which is not the decided width.
- **Alternatives considered**: `useIsMobile` with conditional rendering (768 px, a first-render flash);
  a wrapping toggle group (rejected by the maintainer).

## R5. URL values

- **Decision**: `WINDOW_PARAMS` maps `1 → 1d`, `7 → 7d`; the zod enum lists the five values and
  `.catch("release")` keeps the fallback.
- **Rationale**: a bare number in the URL would be parsed as a number by the router (the existing
  comment in `search.ts`).

## R6. Test data

- **Decision**: the fixture gains windows `1` and `7` computed by hand from its fact records
  (`generated.at` 2026-01-15T08:50:00Z): `7` holds #11 and #13 (2 merges, lead time 7200 s, n = 2), `1`
  holds no merge (0, "No sample" with n = 0). Tests that took windows by position look them up by id.
- **Rationale**: the fixture must match what the collector would write; a 1-day window without a merge
  shows the "No sample" state, and the 7-day one shows counts without a rate.

## R7. Visual baselines

- **Decision**: every Delivery baseline changes (the heading's selector has five buttons); new baselines
  from the pinned container (`npm --prefix dashboard run e2e:update`) or CI's
  `e2e:accept` path (`docs/runbooks/visual-baselines.md`); one new state "delivery in 7 days" and a
  375 px check of the select without sideways scroll.
