import {
  type Dashboard,
  type EdgeKind,
  type GraphEdge,
  type GraphNode,
  type Horizon,
  type NodeType,
} from "@/domain/dashboard";

// The rules of the graph tab (FR-34, ADR-0062; grilling of #200 and #236): the default node, the
// filters, the neighbourhood, the trace and the search. Pure functions over the contract's
// `graph`; the canvas only draws what they return, never the whole graph.

/** More files of one pull request than this collapse into one node in the trace. */
export const FILE_LIMIT = 40;

/**
 * Whether a status retires its node (deprecated, superseded or rejected): the status toggle hides
 * it by default and the canvas draws it dashed.
 */
export function retired(status: string | null): boolean {
  return /^(deprecated|superseded|rejected)/i.test(status ?? "");
}

/** The trace's layers from left to right: requirement or CR → ADR → spec → pull request → file. */
export const LAYERS: Partial<Record<NodeType, number>> = {
  requirement: 0,
  change: 0,
  adr: 1,
  spec: 2,
  "pull-request": 3,
  file: 4,
};
export const LAYER_COUNT = 5;

export interface Link {
  kind: EdgeKind;
  direction: "out" | "in";
  node: string;
}

export interface GraphIndex {
  nodes: Map<string, GraphNode>;
  links: Map<string, Link[]>;
  edges: GraphEdge[];
}

export interface Filters {
  types: readonly NodeType[];
  horizons: readonly Horizon[];
  /** Show deprecated, superseded and rejected nodes too. */
  all: boolean;
}

/** A node as the canvas and the list draw it: a node of the graph or a group of files. */
export interface ShownNode {
  id: string;
  type: NodeType | "files";
  label: string;
  title: string | null;
  status: string | null;
  /** Steps from the selected node (neighbourhood) or the layer (trace). */
  rank: number;
  /** The files of a group node. */
  files?: string[];
}

export interface Shown {
  nodes: ShownNode[];
  edges: GraphEdge[];
  /** Neighbours the filters hide (neighbourhood only). */
  hidden: number;
}

const compare = (a: string, b: string) => a.localeCompare(b, "en", { numeric: true });

export function indexGraph(graph: Dashboard["graph"]): GraphIndex {
  const nodes = new Map(graph.nodes.map((node) => [node.id, node]));
  const links = new Map<string, Link[]>();
  const add = (from: string, link: Link) => {
    const list = links.get(from);
    if (list) list.push(link);
    else links.set(from, [link]);
  };
  const edges = graph.edges.filter((edge) => nodes.has(edge.source) && nodes.has(edge.target));
  for (const edge of edges) {
    add(edge.source, { kind: edge.kind, direction: "out", node: edge.target });
    add(edge.target, { kind: edge.kind, direction: "in", node: edge.source });
  }
  return { nodes, links, edges };
}

/** Whether the filters let a node through; nodes without horizons pass the horizon filter. */
export function passes(node: GraphNode, filters: Filters): boolean {
  if (!filters.types.includes(node.type)) return false;
  if (node.horizons.length > 0 && !node.horizons.some((horizon) => filters.horizons.includes(horizon))) return false;
  return filters.all || !retired(node.status);
}

/**
 * The node the tab opens on: locally the roadmap item of the current branch's issue, otherwise the
 * current epic, otherwise the first item (or node).
 */
export function defaultNode(dashboard: Dashboard, index: GraphIndex): string | null {
  const issue = dashboard.status.branch.issue;
  if (dashboard.generated.mode === "local" && issue) {
    const items = dashboard.items.filter((item) => item.issue === issue && index.nodes.has(item.id));
    const item = items.find((candidate) => candidate.kind !== "epic") ?? items[0];
    if (item) return item.id;
  }
  const epic = dashboard.status.roadmap.epic?.id;
  if (epic && index.nodes.has(epic)) return epic;
  const first = dashboard.items.find((item) => index.nodes.has(item.id))?.id;
  return first ?? dashboard.graph.nodes[0]?.id ?? null;
}

function toShown(node: GraphNode, rank: number): ShownNode {
  return { id: node.id, type: node.type, label: node.label, title: node.title, status: node.status, rank };
}

function edgesWithin(index: GraphIndex, ids: Set<string>): GraphEdge[] {
  return index.edges.filter((edge) => ids.has(edge.source) && ids.has(edge.target));
}

/** The selected node and the visible nodes up to `depth` steps away (edges in either direction). */
export function neighbourhood(index: GraphIndex, selected: string, depth: number, filters: Filters): Shown {
  const start = index.nodes.get(selected);
  if (!start) return { nodes: [], edges: [], hidden: 0 };
  const distance = new Map<string, number>([[selected, 0]]);
  const hidden = new Set<string>();
  let frontier = [selected];
  for (let step = 1; step <= depth; step++) {
    const next: string[] = [];
    for (const id of frontier) {
      for (const link of index.links.get(id) ?? []) {
        if (distance.has(link.node)) continue;
        const node = index.nodes.get(link.node);
        if (!node) continue;
        if (!passes(node, filters)) {
          hidden.add(link.node);
          continue;
        }
        distance.set(link.node, step);
        next.push(link.node);
      }
    }
    frontier = next;
  }
  const ids = new Set(distance.keys());
  const nodes = [...distance]
    .map(([id, rank]) => toShown(index.nodes.get(id) as GraphNode, rank))
    .sort((a, b) => a.rank - b.rank || compare(a.id, b.id));
  return { nodes, edges: edgesWithin(index, ids), hidden: [...hidden].filter((id) => !ids.has(id)).length };
}

/** Whether a trace can start at this node (its type is one of the trace's layers). */
export function traceable(node: GraphNode | undefined): boolean {
  return node !== undefined && LAYERS[node.type] !== undefined;
}

/**
 * The trace of a node: everything upstream (strictly lower layers) and downstream (strictly higher
 * layers) at once, following edges in either direction. Honours only the status toggle; more than
 * FILE_LIMIT files of one pull request become one node `files:<pull request>`.
 */
export function trace(index: GraphIndex, selected: string, all: boolean): Shown | null {
  const start = index.nodes.get(selected);
  if (!start || !traceable(start)) return null;
  const layerOf = (id: string) => {
    const node = index.nodes.get(id);
    return node ? LAYERS[node.type] : undefined;
  };
  const ids = new Set([selected]);
  for (const towards of [-1, 1]) {
    const queue = [selected];
    for (let id = queue.shift(); id !== undefined; id = queue.shift()) {
      const layer = layerOf(id) as number;
      for (const link of index.links.get(id) ?? []) {
        const next = layerOf(link.node);
        if (next === undefined || Math.sign(next - layer) !== towards || ids.has(link.node)) continue;
        const node = index.nodes.get(link.node) as GraphNode;
        if (!all && retired(node.status)) continue;
        ids.add(link.node);
        queue.push(link.node);
      }
    }
  }
  // Collapse the files of a pull request with more than FILE_LIMIT of them in the trace; a file
  // that another (small) pull request or the selection needs stays a node of its own.
  const filesOf = (pr: string) =>
    (index.links.get(pr) ?? []).filter((link) => link.kind === "file" && link.direction === "out" && ids.has(link.node)).map((link) => link.node);
  const prs = [...ids].filter((id) => index.nodes.get(id)?.type === "pull-request");
  const large = prs.filter((pr) => filesOf(pr).length > FILE_LIMIT);
  const kept = new Set([selected, ...prs.filter((pr) => !large.includes(pr)).flatMap(filesOf)]);
  const groups: ShownNode[] = [];
  const groupEdges: GraphEdge[] = [];
  for (const pr of large) {
    const files = filesOf(pr).filter((file) => !kept.has(file)).sort(compare);
    if (files.length === 0) continue;
    for (const file of files) ids.delete(file);
    const id = `files:${pr}`;
    const paths = files.map((file) => index.nodes.get(file)?.path ?? file);
    groups.push({ id, type: "files", label: String(files.length), title: null, status: null, rank: LAYERS.file as number, files: paths });
    groupEdges.push({ kind: "file", source: pr, target: id });
  }
  const nodes = [...ids]
    .map((id) => toShown(index.nodes.get(id) as GraphNode, layerOf(id) as number))
    .concat(groups)
    .sort((a, b) => a.rank - b.rank || compare(a.id, b.id));
  return { nodes, edges: edgesWithin(index, ids).concat(groupEdges), hidden: 0 };
}

/** Nodes whose ID, label or title contain the query: ID or label prefix first, then by ID. */
export function searchNodes(index: GraphIndex, query: string, limit = 8): GraphNode[] {
  const needle = query.trim().toLowerCase();
  if (!needle) return [];
  const scored: [number, GraphNode][] = [];
  for (const node of index.nodes.values()) {
    const id = node.id.toLowerCase();
    const label = node.label.toLowerCase();
    const score = id.startsWith(needle) || label.startsWith(needle)
      ? 0
      : id.includes(needle) || label.includes(needle)
        ? 1
        : (node.title ?? "").toLowerCase().includes(needle)
          ? 2
          : -1;
    if (score >= 0) scored.push([score, node]);
  }
  return scored
    .sort(([a, left], [b, right]) => a - b || compare(left.id, right.id))
    .slice(0, limit)
    .map(([, node]) => node);
}

/** The files a pull request changed: its squash commit when merged, else what GitHub reports. */
export function pullRequestFiles(dashboard: Dashboard, id: string): string[] {
  const number = Number(id.replace(/^pr:/, ""));
  const merged = dashboard.merged.find((change) => change.pull_request === number);
  if (merged) return merged.files;
  return dashboard.github.pull_requests.find((pr) => pr.number === number)?.files ?? [];
}

/** The neighbours of a node grouped by edge kind and direction, in a stable order. */
export function neighbours(index: GraphIndex, id: string): { kind: EdgeKind; direction: "out" | "in"; nodes: GraphNode[] }[] {
  const groups = new Map<string, { kind: EdgeKind; direction: "out" | "in"; nodes: GraphNode[] }>();
  for (const link of index.links.get(id) ?? []) {
    const node = index.nodes.get(link.node);
    if (!node) continue;
    const key = `${link.kind}:${link.direction}`;
    const group = groups.get(key) ?? { kind: link.kind, direction: link.direction, nodes: [] };
    if (!group.nodes.includes(node)) group.nodes.push(node);
    groups.set(key, group);
  }
  const order: EdgeKind[] = ["cites", "after", "issue", "pull-request", "file"];
  return [...groups.values()]
    .map((group) => ({ ...group, nodes: group.nodes.sort((a, b) => compare(a.id, b.id)) }))
    .sort((a, b) => order.indexOf(a.kind) - order.indexOf(b.kind) || a.direction.localeCompare(b.direction) * -1);
}
