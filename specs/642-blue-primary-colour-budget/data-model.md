# Data model: tokens and tones (#642)

## Colour tokens that change

| Token | Light before | Light after | Dark before | Dark after |
|---|---|---|---|---|
| `primary` | `oklch(0.205 0 0)` | `oklch(0.488 0.243 264.376)` | `oklch(0.922 0 0)` | `oklch(0.488 0.243 264.376)` |
| `primary-foreground` | `oklch(0.985 0 0)` | unchanged | `oklch(0.205 0 0)` | `oklch(0.985 0 0)` |
| `sidebar-primary` | `oklch(0.205 0 0)` | `oklch(0.488 0.243 264.376)` | `oklch(0.488 0.243 264.376)` | unchanged |
| `sidebar-primary-foreground` | `oklch(0.985 0 0)` | unchanged | `oklch(0.985 0 0)` | unchanged |
| `ring` | `oklch(0.6 0 0)` | `oklch(0.488 0.243 264.376)` | `oklch(0.556 0 0)` | unchanged |

Every other token keeps its value, `sidebar-ring` included. No token is added.

## Tones

| Tone | Look in `StatusBadge` | Meaning (colour budget) |
|---|---|---|
| `destructive` | tint 10 %/16 %, border 38 %, dot, text `foreground` | exception: blocked, failing, conflict |
| `warning` | tint 10 %/16 %, border 38 %, dot, text `foreground` | exception: awaits decision, needs clarification |
| `info` | outline, dot | happening now: in progress, in review, ready, open, running |
| `success` | outline, dot | settled well: done, merged, accepted, pass |
| `neutral` | outline, grey dot | planned, draft, pending, rejected, retired, unknown |

## Priorities

| Priority | Look in `PriorityBadge` |
|---|---|
| `P0`, `P1` | destructive tint and border, no dot, text `foreground` |
| `P2`, `P3` | outline, no dot |

## Issue types

| Type | lucide icon |
|---|---|
| `epic` | `LayersIcon` |
| `story` | `BookmarkIcon` |
| `task` | `SquareCheckIcon` |
| `bug` | `BugIcon` |
