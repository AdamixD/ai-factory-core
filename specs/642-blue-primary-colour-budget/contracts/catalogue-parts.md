# Contract: catalogue status parts (data-table block)

Exported from `@/components/blocks/data-table` in every `react` product.

## `StatusBadge` (props unchanged)

```ts
type StatusTone = "neutral" | "info" | "success" | "warning" | "destructive";
function StatusBadge(props: { label: string; tone: StatusTone }): JSX.Element;
```

- Always renders `label` and an `aria-hidden` dot in the tone.
- `destructive`, `warning`: tinted background (`bg-<tone>/10`, dark `/16`), border `<tone>/38`, text `foreground`.
- `info`, `success`, `neutral`: outline badge as before.
- `statusColumn` renders it unchanged.

## `PriorityBadge` (new)

```ts
type Priority = "P0" | "P1" | "P2" | "P3";
function PriorityBadge(props: { priority: Priority }): JSX.Element;
```

- Renders the priority as its label, never a dot.
- `P0`, `P1`: the destructive tint of `StatusBadge`; `P2`, `P3`: outline badge.

## `TypeIcon` (new)

```ts
type IssueType = "epic" | "story" | "task" | "bug";
function TypeIcon(props: { type: IssueType; label: string; className?: string }): JSX.Element;
```

- A lucide icon per type (`LayersIcon`, `BookmarkIcon`, `SquareCheckIcon`, `BugIcon`), `size-3`,
  `text-muted-foreground`, `shrink-0`; `role="img"` and `aria-label={label}` (the caller's words, in its locale).
- Never coloured by type; `className` is for layout only.
