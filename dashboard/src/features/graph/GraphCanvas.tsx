import cytoscape from "cytoscape";
import { useEffect, useRef } from "react";
import { statusTone, type Tone } from "@/domain/dashboard";
import { LAYER_COUNT, type Shown, type ShownNode } from "./graph";

// The canvas of the graph tab (FR-34, ADR-0062): Cytoscape.js draws only what the graph module
// returns – a neighbourhood or a trace – with deterministic layouts and no animation, so the
// visual baselines are stable. The organisation's chart tokens are achromatic, so a node's type is
// its shape and shade (with a legend) and its status the colour of its border; every colour is
// read from the tokens and redrawn when the theme changes. The canvas is a picture for sighted
// users: the page lists the same nodes as keyboard-operable buttons.

type ShapeName = "round-rectangle" | "pentagon" | "diamond" | "hexagon" | "ellipse" | "rectangle" | "round-triangle" | "octagon";

const SHAPES: Record<ShownNode["type"], ShapeName> = {
  requirement: "round-rectangle",
  change: "pentagon",
  adr: "diamond",
  item: "hexagon",
  issue: "ellipse",
  spec: "rectangle",
  "pull-request": "round-triangle",
  file: "octagon",
  files: "octagon",
};

/** The token that shades each type (darker for the types nearer the code). */
const SHADES: Record<ShownNode["type"], string> = {
  requirement: "--chart-1",
  change: "--chart-1",
  adr: "--chart-2",
  item: "--muted",
  issue: "--muted",
  spec: "--chart-3",
  "pull-request": "--chart-4",
  file: "--chart-5",
  files: "--chart-5",
};

const TONES: Record<Tone, string> = {
  success: "--success",
  info: "--info",
  warning: "--warning",
  destructive: "--destructive",
  neutral: "--muted-foreground",
};

const RETIRED = /^(deprecated|superseded|rejected|dropped)/i;

type Rgb = [number, number, number];

/**
 * A token's colour as an RGB tuple, painted over the page background (tokens with alpha become
 * opaque), since Cytoscape cannot parse oklch(); Cytoscape takes the tuple as it is.
 */
function tokenColour(name: string): Rgb {
  const root = getComputedStyle(document.documentElement);
  const context = document.createElement("canvas").getContext("2d", { willReadFrequently: true });
  if (!context) return [128, 128, 128];
  for (const token of ["--background", name]) {
    context.fillStyle = root.getPropertyValue(token).trim();
    context.fillRect(0, 0, 1, 1);
  }
  const [r = 128, g = 128, b = 128] = context.getImageData(0, 0, 1, 1).data;
  return [r, g, b];
}

function styles(): cytoscape.StylesheetJson {
  // Cytoscape's types name colours as strings; its parser takes RGB tuples too.
  const colour = (name: string) => tokenColour(name) as unknown as string;
  const foreground = colour("--foreground");
  const background = colour("--background");
  const typeStyles = (Object.keys(SHAPES) as ShownNode["type"][]).map((type) => ({
    selector: `node[type = "${type}"]`,
    style: { shape: SHAPES[type], "background-color": colour(SHADES[type]) },
  }));
  const toneStyles = (Object.keys(TONES) as Tone[]).map((tone) => ({
    selector: `node[tone = "${tone}"]`,
    style: { "border-color": colour(TONES[tone]) },
  }));
  return [
    {
      selector: "node",
      style: {
        label: "data(label)",
        width: 28,
        height: 28,
        "border-width": 3,
        "font-family": getComputedStyle(document.body).fontFamily || "sans-serif",
        "font-size": 11,
        color: foreground,
        "text-valign": "bottom",
        "text-margin-y": 4,
        "text-background-color": background,
        "text-background-opacity": 0.85,
        "text-background-padding": "2px",
        "text-wrap": "ellipsis",
        "text-max-width": "140px",
      },
    },
    ...typeStyles,
    ...toneStyles,
    { selector: "node[?retired]", style: { "border-style": "dashed", opacity: 0.7 } },
    { selector: 'node[type = "files"]', style: { label: "data(label)", "text-valign": "center", "text-margin-y": 0, color: background, "text-background-opacity": 0 } },
    {
      selector: "node[?selected]",
      style: { width: 40, height: 40, "border-width": 5, "border-color": colour("--ring"), "font-weight": "bold", "z-index": 10 },
    },
    {
      selector: "edge",
      style: {
        width: 1.5,
        "line-color": colour("--muted-foreground"),
        "target-arrow-color": colour("--muted-foreground"),
        "target-arrow-shape": "triangle",
        "arrow-scale": 0.8,
        "curve-style": "bezier",
        opacity: 0.6,
      },
    },
    { selector: 'edge[kind = "after"]', style: { "line-style": "dashed" } },
  ];
}

function elements(shown: Shown, selected: string): cytoscape.ElementDefinition[] {
  const nodes = shown.nodes.map((node) => ({
    group: "nodes" as const,
    data: {
      id: node.id,
      label: node.label,
      type: node.type,
      rank: node.rank,
      tone: node.type === "files" ? "neutral" : statusTone(node.status),
      retired: RETIRED.test(node.status ?? ""),
      selected: node.id === selected,
    },
  }));
  const edges = shown.edges.map((edge) => ({
    group: "edges" as const,
    data: { id: `${edge.source}->${edge.target}:${edge.kind}`, source: edge.source, target: edge.target, kind: edge.kind },
  }));
  return [...nodes, ...edges];
}

/** Columns by layer, rows by order, centred (trace). */
function tracePositions(shown: Shown): Record<string, { x: number; y: number }> {
  const columns: string[][] = Array.from({ length: LAYER_COUNT }, () => []);
  for (const node of shown.nodes) columns[node.rank]?.push(node.id);
  const positions: Record<string, { x: number; y: number }> = {};
  columns.forEach((ids, layer) => {
    ids.forEach((id, row) => {
      positions[id] = { x: layer * 220, y: (row - (ids.length - 1) / 2) * 72 };
    });
  });
  return positions;
}

export function GraphCanvas({
  shown,
  selected,
  mode,
  label,
  onSelect,
}: {
  shown: Shown;
  selected: string;
  mode: "neighbourhood" | "trace";
  label: string;
  onSelect: (id: string) => void;
}) {
  const container = useRef<HTMLDivElement>(null);
  const graph = useRef<cytoscape.Core | null>(null);
  const select = useRef(onSelect);
  useEffect(() => {
    select.current = onSelect;
  });

  useEffect(() => {
    if (!container.current) return;
    const cy = cytoscape({
      container: container.current,
      style: styles(),
      minZoom: 0.2,
      maxZoom: 3,
      wheelSensitivity: 0.3,
      boxSelectionEnabled: false,
      autoungrabify: true,
    });
    cy.on("tap", "node", (event) => select.current(String(event.target.id())));
    graph.current = cy;
    const observer = new MutationObserver(() => cy.style(styles()));
    observer.observe(document.documentElement, { attributes: true, attributeFilter: ["class"] });
    // Keep the picture in view when the container changes size (sidebar, window).
    const resize = new ResizeObserver(() => {
      cy.resize();
      cy.fit(undefined, 40);
    });
    resize.observe(container.current);
    return () => {
      resize.disconnect();
      observer.disconnect();
      cy.destroy();
      graph.current = null;
    };
  }, []);

  useEffect(() => {
    const cy = graph.current;
    if (!cy) return;
    cy.batch(() => {
      cy.elements().remove();
      cy.add(elements(shown, selected));
    });
    const maxRank = Math.max(0, ...shown.nodes.map((node) => node.rank));
    const layout: cytoscape.LayoutOptions =
      mode === "trace"
        ? { name: "preset", positions: tracePositions(shown), fit: true, padding: 40, animate: false }
        : {
            name: "concentric",
            concentric: (node: cytoscape.NodeSingular) => maxRank - Number(node.data("rank")),
            levelWidth: () => 1,
            minNodeSpacing: 36,
            fit: true,
            padding: 40,
            animate: false,
          };
    cy.layout(layout).run();
  }, [shown, selected, mode]);

  return <div ref={container} role="img" aria-label={label} className="h-112 w-full rounded-lg border bg-background md:h-136" />;
}
