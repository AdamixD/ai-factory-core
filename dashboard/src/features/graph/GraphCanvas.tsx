import cytoscape from "cytoscape";
import { useEffect, useRef, useState } from "react";
import { statusTone, type Tone } from "@/domain/dashboard";
import { LAYER_COUNT, retired, type Shown, type ShownNode } from "./graph";
import { SHADES, SHAPES, TONES } from "./marks";

// The canvas of the graph tab (FR-34, ADR-0062): Cytoscape.js draws only what the graph module
// returns – a neighbourhood or a trace – with deterministic layouts and no animation, so the
// visual baselines are stable. The organisation's chart tokens are achromatic, so a node's type is
// its shape and shade (with a legend) and its status the colour of its border; every colour is
// read from the tokens and redrawn when the theme changes. The canvas is a picture for sighted
// users: the page lists the same nodes as keyboard-operable buttons. After every layout and resize
// the picture is fitted and its zoom held between MIN_ZOOM and MAX_ZOOM, so labels stay readable
// and in scale with the page's text; a clamped picture is centred on the selected node, then
// panned so as much of it shows as fits.

const MIN_ZOOM = 0.75;
const MAX_ZOOM = 1.25;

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
    // The trace's zoom may be held at MIN_ZOOM: 16 px labels stay at least 12 px on screen.
    { selector: "node[?trace]", style: { "font-size": 16, "text-max-width": "170px" } },
    { selector: 'node[type = "files"]', style: { label: "data(label)", "text-valign": "center", "text-margin-y": 0, color: background, "text-background-opacity": 0 } },
    {
      selector: "node[?selected]",
      style: { width: 40, height: 40, "border-width": 5, "border-color": colour("--foreground"), "font-weight": "bold", "z-index": 10 },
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

function elements(shown: Shown, selected: string, inTrace: boolean): cytoscape.ElementDefinition[] {
  const nodes = shown.nodes.map((node) => ({
    group: "nodes" as const,
    data: {
      id: node.id,
      label: node.label,
      type: node.type,
      rank: node.rank,
      // A retired node is dashed and neutral, so red means only failing or blocked.
      tone: node.type === "files" || retired(node.status) ? "neutral" : statusTone(node.status),
      retired: retired(node.status),
      selected: node.id === selected,
      trace: inTrace,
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
      positions[id] = { x: layer * 180, y: (row - (ids.length - 1) / 2) * 64 };
    });
  });
  return positions;
}

/** Fit the picture, then hold the zoom in [MIN_ZOOM, MAX_ZOOM], centred on the selection when held. */
function frame(cy: cytoscape.Core, selected: string) {
  framed(cy, selected);
  // A fitted pan is fractional, and a picture moved by a fraction of a pixel rasterises every
  // edge and label differently: hold the pan on whole pixels, so every run draws the same pixels.
  const { x, y } = cy.pan();
  cy.pan({ x: Math.round(x), y: Math.round(y) });
}

function framed(cy: cytoscape.Core, selected: string) {
  cy.fit(undefined, 40);
  const zoom = cy.zoom();
  const held = Math.min(MAX_ZOOM, Math.max(MIN_ZOOM, zoom));
  if (held === zoom) return;
  cy.zoom(held);
  cy.center(cy.$id(selected));
  // Then, per axis, centre a picture that fits; for one that does not, close the empty margin the
  // centring left, so as much of it shows as fits while the selection stays in view (a trace
  // starts at its leftmost or rightmost layer).
  const box = cy.elements().renderedBoundingBox();
  const edge = 40;
  const pan = (low: number, high: number, size: number) => {
    if (high - low <= size - 2 * edge) return (size - low - high) / 2;
    if (low > edge) return edge - low;
    return high < size - edge ? size - edge - high : 0;
  };
  cy.panBy({ x: pan(box.x1, box.x2, cy.width()), y: pan(box.y1, box.y2, cy.height()) });
}

/**
 * Draw every element straight onto the canvas, without Cytoscape's texture caches. The canvas
 * renderer first paints elements from low-resolution bitmaps and refines them in idle frames
 * within a time budget, so the pixels of a settled picture depend on how fast the machine was
 * (CI runs differed by about 1–2 thousand pixels between attempts). The graphs here are small,
 * so drawing directly costs nothing visible. Cytoscape has no option for it: the caches are
 * replaced on the renderer of the pinned version (3.35.0); a renderer without them is left alone.
 */
function drawDirectly(cy: cytoscape.Core) {
  type Cache = { getElement?: unknown; getLayers?: unknown };
  const renderer = (cy as unknown as { renderer?: () => { data?: Record<string, Cache | undefined> } }).renderer?.();
  const data = renderer?.data;
  if (!data) return;
  for (const name of ["eleTxrCache", "lblTxrCache", "slbTxrCache", "tlbTxrCache"]) {
    const cache = data[name];
    if (cache && typeof cache.getElement === "function") cache.getElement = () => null;
  }
  const layers = data.lyrTxrCache;
  if (layers && typeof layers.getLayers === "function") layers.getLayers = () => null;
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
  const [instance, setInstance] = useState<cytoscape.Core | null>(null);
  const select = useRef(onSelect);
  const current = useRef(selected);
  useEffect(() => {
    select.current = onSelect;
    current.current = selected;
  });

  // Cytoscape measures every label when it first styles it and keeps that width: an instance made
  // before the web font has loaded lays out labels in the fallback font. So the instance is made
  // only once `document.fonts.ready` resolves, and the elements are laid out after that.
  const [ready, setReady] = useState(false);
  useEffect(() => {
    let alive = true;
    void document.fonts.ready.then(() => {
      if (alive) setReady(true);
    });
    return () => {
      alive = false;
    };
  }, []);

  useEffect(() => {
    const element = container.current;
    if (!ready || !element) return;
    const cy = cytoscape({
      container: element,
      style: styles(),
      minZoom: 0.2,
      maxZoom: 3,
      wheelSensitivity: 0.3,
      boxSelectionEnabled: false,
      autoungrabify: true,
    });
    drawDirectly(cy);
    cy.on("tap", "node", (event) => select.current(String(event.target.id())));
    const observer = new MutationObserver(() => cy.style(styles()));
    observer.observe(document.documentElement, { attributes: true, attributeFilter: ["class"] });
    // Keep the picture in view when the container changes size (sidebar, window).
    const resize = new ResizeObserver(() => {
      cy.resize();
      frame(cy, current.current);
    });
    resize.observe(element);
    setInstance(cy);
    return () => {
      resize.disconnect();
      observer.disconnect();
      cy.destroy();
      setInstance(null);
    };
  }, [ready]);

  useEffect(() => {
    const cy = instance;
    const element = container.current;
    if (!cy || !element) return;
    element.dataset.layout = "running";
    cy.batch(() => {
      cy.elements().remove();
      cy.add(elements(shown, selected, mode === "trace"));
    });
    const maxRank = Math.max(0, ...shown.nodes.map((node) => node.rank));
    const layout: cytoscape.LayoutOptions =
      mode === "trace"
        ? { name: "preset", positions: tracePositions(shown), fit: false, animate: false }
        : {
            name: "concentric",
            concentric: (node: cytoscape.NodeSingular) => maxRank - Number(node.data("rank")),
            levelWidth: () => 1,
            minNodeSpacing: 36,
            fit: false,
            animate: false,
          };
    // Both layouts are synchronous without animation; `layoutstop` marks the picture as settled
    // (the end-to-end tests wait for data-layout="done" before they act on or check the page).
    const run = cy.layout(layout);
    run.one("layoutstop", () => {
      frame(cy, selected);
      element.dataset.layout = "done";
    });
    run.run();
  }, [instance, shown, selected, mode]);

  return <div ref={container} role="img" aria-label={label} data-layout="pending" className="h-112 w-full rounded-lg border bg-background md:h-136" />;
}
