import { z } from "zod";
import type { UrlSearch } from "@/components/blocks/navigation";
import { type Horizon, HORIZONS, NODE_TYPES, type NodeType } from "@/domain/dashboard";

/** The types shown by default: every type but files (grilling of #236). */
export const DEFAULT_TYPES: NodeType[] = NODE_TYPES.filter((type) => type !== "file");
export const VIEWS = ["neighbourhood", "trace"] as const;

export interface GraphSearch extends Record<string, unknown> {
  /** The selected node; empty for the default node. */
  node: string;
  depth: 1 | 2;
  view: (typeof VIEWS)[number];
  types: NodeType[];
  horizons: Horizon[];
  /** Show deprecated, superseded and rejected nodes too. */
  all: boolean;
  /** The pull request whose collapsed files the details list (`pr:71`); empty for none. */
  files: string;
}

/** The URL state of the graph tab (src/app/routes.tsx validates it; FR-002 of spec 236). */
export const graphSearch: UrlSearch<GraphSearch> = {
  schema: z.object({
    node: z.string().max(300).catch(""),
    depth: z.union([z.literal(1), z.literal(2)]).catch(1),
    view: z.enum(VIEWS).catch("neighbourhood"),
    types: z.array(z.enum(NODE_TYPES)).max(NODE_TYPES.length).catch(DEFAULT_TYPES),
    horizons: z.array(z.enum(HORIZONS)).max(HORIZONS.length).catch([...HORIZONS]),
    all: z.boolean().catch(false),
    files: z.string().max(300).catch(""),
  }),
  defaults: { node: "", depth: 1, view: "neighbourhood", types: DEFAULT_TYPES, horizons: [...HORIZONS], all: false, files: "" },
};
