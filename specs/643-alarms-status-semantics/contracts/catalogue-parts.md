# Contract: the new catalogue items

| Item | Type | Files (catalogue → product) | npm dependencies | Registry dependencies |
|---|---|---|---|---|
| `progress` | `registry:ui` | `ui/progress.tsx` → `src/components/ui/progress.tsx` | – (Base UI, `cn`) | – |
| `chart` | `registry:ui` | `ui/chart.tsx` → `src/components/ui/chart.tsx` | `recharts` 3.8.0, `react-is` | `card` |
| `sparkline` | `registry:block` | `blocks/sparkline.tsx` → `src/components/blocks/sparkline.tsx` (+ its test, not copied) | – | `chart` |

## `Sparkline` (block)

```ts
export function Sparkline(props: { data: readonly (number | null)[]; className?: string }): JSX.Element | null
```

- Draws one grey line (`--muted-foreground`) through the values in order; a `null` is a gap.
- No axes, grid, tooltip, legend, dots or animation; `aria-hidden`; the caller shows the values in words.
- Renders nothing with fewer than two values.
- Default size: the width of its container, 32 px high (`h-8 w-full`), overridable by `className`.

## `Progress` (CLI component)

The CLI's `Progress`, `ProgressTrack`, `ProgressIndicator`, `ProgressLabel`, `ProgressValue`, unchanged apart from
`postprocess.py`'s token mappings. The dashboard composes a grey indicator; the primary indicator of the CLI default
stays for products.

## Product sync (breaking, ADR-0074)

A product adds `"recharts": "3.8.0"` and `"react-is": "<pinned>"` to `web/package.json` and runs `npm install` in the
sync pull request (`docs/runbooks/product-sync.md`).
