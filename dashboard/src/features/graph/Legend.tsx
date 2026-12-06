import type { NodeType } from "@/domain/dashboard";
import { useText } from "@/lib/text";

// The legend of the graph's canvas and the type marks of its lists: the same shape and shade per
// type as GraphCanvas (SHAPES, SHADES), drawn in SVG with the tokens themselves.

const SHAPE_SVG: Record<NodeType, string> = {
  requirement: "M3 3h10a2 2 0 0 1 2 2v6a2 2 0 0 1-2 2H3a2 2 0 0 1-2-2V5a2 2 0 0 1 2-2z",
  change: "M8 1l7 5-2.7 8H3.7L1 6z",
  adr: "M8 1l7 7-7 7-7-7z",
  item: "M4.5 2h7L15 8l-3.5 6h-7L1 8z",
  issue: "M8 1a7 7 0 1 1 0 14A7 7 0 0 1 8 1z",
  spec: "M1.5 2.5h13v11h-13z",
  "pull-request": "M8 1.5l7 12.5H1z",
  file: "M5 1h6l4 4v6l-4 4H5l-4-4V5z",
};

const SHADE: Record<NodeType, string> = {
  requirement: "var(--chart-1)",
  change: "var(--chart-1)",
  adr: "var(--chart-2)",
  item: "var(--muted)",
  issue: "var(--muted)",
  spec: "var(--chart-3)",
  "pull-request": "var(--chart-4)",
  file: "var(--chart-5)",
};

export function TypeMark({ type }: { type: NodeType }) {
  return (
    <svg aria-hidden="true" viewBox="0 0 16 16" className="size-4 shrink-0">
      <path d={SHAPE_SVG[type]} fill={SHADE[type]} stroke="var(--muted-foreground)" strokeWidth="1" />
    </svg>
  );
}

export function Legend({ types }: { types: readonly NodeType[] }) {
  const t = useText();
  return (
    <div className="flex flex-col gap-2 text-sm">
      <h3 className="sr-only">{t.graph.legend}</h3>
      <ul className="flex flex-wrap gap-x-4 gap-y-1">
        {types.map((type) => (
          <li key={type} className="flex items-center gap-1.5">
            <TypeMark type={type} />
            {t.graph.typeNames[type]}
          </li>
        ))}
      </ul>
    </div>
  );
}
