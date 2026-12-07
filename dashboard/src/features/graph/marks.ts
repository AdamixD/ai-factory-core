import type { Tone } from "@/domain/dashboard";
import type { ShownNode } from "./graph";

// The marks of the graph tab, shared by the canvas (GraphCanvas) and its legend (Legend) so the two
// cannot drift: a node's type is a shape and a shade token, its status the tone of its border.

export type ShapeName = "round-rectangle" | "pentagon" | "diamond" | "hexagon" | "ellipse" | "rectangle" | "round-triangle" | "octagon";

/** The shape of each type (Cytoscape's shape names). */
export const SHAPES: Record<ShownNode["type"], ShapeName> = {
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
export const SHADES: Record<ShownNode["type"], string> = {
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

/** The token of each status tone, drawn as the node's border. */
export const TONES: Record<Tone, string> = {
  success: "--success",
  info: "--info",
  warning: "--warning",
  destructive: "--destructive",
  neutral: "--muted-foreground",
};
