import type { NodeType, Tone } from "@/domain/dashboard";
import { useText } from "@/lib/text";
import { SHADES, type ShapeName, SHAPES, TONES } from "./marks";

// The legend of the graph's canvas and the type marks of its lists: the shapes, shades and border
// tones of the canvas (./marks), drawn in SVG with the tokens themselves. The status legend says in
// words what each border colour means, so the status is never told by colour alone.

const SHAPE_SVG: Record<ShapeName, string> = {
  "round-rectangle": "M3 3h10a2 2 0 0 1 2 2v6a2 2 0 0 1-2 2H3a2 2 0 0 1-2-2V5a2 2 0 0 1 2-2z",
  pentagon: "M8 1l7 5-2.7 8H3.7L1 6z",
  diamond: "M8 1l7 7-7 7-7-7z",
  hexagon: "M4.5 2h7L15 8l-3.5 6h-7L1 8z",
  ellipse: "M8 1a7 7 0 1 1 0 14A7 7 0 0 1 8 1z",
  rectangle: "M1.5 2.5h13v11h-13z",
  "round-triangle": "M8 1.5l7 12.5H1z",
  octagon: "M5 1h6l4 4v6l-4 4H5l-4-4V5z",
};

const STATUS_TONES: Tone[] = ["success", "info", "warning", "destructive", "neutral"];

export function TypeMark({ type }: { type: NodeType }) {
  return (
    <svg aria-hidden="true" viewBox="0 0 16 16" className="size-4 shrink-0">
      <path d={SHAPE_SVG[SHAPES[type]]} fill={`var(${SHADES[type]})`} stroke="var(--muted-foreground)" strokeWidth="1" />
    </svg>
  );
}

function StatusMark({ tone, dashed = false }: { tone: Tone; dashed?: boolean }) {
  return (
    <svg aria-hidden="true" viewBox="0 0 16 16" className="size-4 shrink-0">
      <circle cx="8" cy="8" r="6" fill="var(--background)" stroke={`var(${TONES[tone]})`} strokeWidth="3" strokeDasharray={dashed ? "3 2" : undefined} />
    </svg>
  );
}

export function Legend({ types }: { types: readonly NodeType[] }) {
  const t = useText();
  return (
    <div className="flex flex-col gap-2 text-sm">
      <ul aria-label={t.graph.legendTypes} className="flex flex-wrap gap-x-4 gap-y-1">
        {types.map((type) => (
          <li key={type} className="flex items-center gap-1.5">
            <TypeMark type={type} />
            {t.graph.typeNames[type]}
          </li>
        ))}
      </ul>
      <ul aria-label={t.graph.legendStatuses} className="flex flex-wrap gap-x-4 gap-y-1">
        {STATUS_TONES.map((tone) => (
          <li key={tone} className="flex items-center gap-1.5">
            <StatusMark tone={tone} />
            {t.graph.statusLegend[tone]}
          </li>
        ))}
        <li className="flex items-center gap-1.5">
          <StatusMark tone="neutral" dashed />
          {t.graph.statusLegend.retired}
        </li>
      </ul>
    </div>
  );
}
