# Contract: the new catalogue items

| Item | Type | Files (catalogue → product) | npm dependencies | Registry dependencies |
|---|---|---|---|---|
| `progress` | `registry:ui` | `ui/progress.tsx` → `src/components/ui/progress.tsx` | – (Base UI, `cn`) | – |
| `chart` | `registry:ui` | `ui/chart.tsx` → `src/components/ui/chart.tsx` | `recharts` 3.8.0, `react-is` | `card` |
| `sparkline` | `registry:block` | `blocks/sparkline.tsx` → `src/components/blocks/sparkline.tsx` (+ `blocks/sparkline.test.tsx`, which runs in every product like the other blocks' tests) | `cn`, `recharts` | `chart` |

## `Sparkline` (block)

```ts
export function Sparkline(props: { data: readonly (number | null)[]; className?: string }): JSX.Element | null
```

- Draws one grey line (`--muted-foreground`) through the values in order; a `null` is a gap; a value with no value
  beside it, which no line reaches, is a 1.5 px dot, so a series broken by gaps still shows.
- No axes, grid, tooltip, legend, other dots or animation; `aria-hidden`; the caller shows the values in words.
- Renders nothing with fewer than two values.
- Default size: the width of its container, 32 px high (`h-8 w-full`), overridable by `className`.

## `Progress` (CLI component)

The CLI's `Progress`, `ProgressTrack`, `ProgressIndicator`, `ProgressLabel`, `ProgressValue`, with one change by
`postprocess.py`: the indicator is grey (`bg-muted-foreground`, the colour budget of ADR-0113) and its width is not
animated (E8). Products and the dashboard use it unchanged.

## Product sync (breaking, ADR-0074)

A product adds `"recharts": "3.8.0"` and `"react-is": "<pinned>"` to `web/package.json` and runs `npm install` in the
sync pull request (`docs/runbooks/product-sync.md`).
