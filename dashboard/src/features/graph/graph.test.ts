import { describe, expect, it } from "vitest";
import { type Dashboard, type GraphEdge, type GraphNode, HORIZONS } from "@/domain/dashboard";
import { fixture } from "@/test/fixture";
import {
  defaultNode,
  FILE_LIMIT,
  type Filters,
  indexGraph,
  neighbourhood,
  neighbours,
  passes,
  retired,
  pullRequestFiles,
  searchNodes,
  trace,
} from "./graph";
import { DEFAULT_TYPES } from "./search";

const DEFAULTS: Filters = { types: DEFAULT_TYPES, horizons: HORIZONS, all: false };
const ids = (nodes: { id: string }[]) => nodes.map((node) => node.id).sort();

function node(id: string, type: GraphNode["type"], extra: Partial<GraphNode> = {}): GraphNode {
  return { id, type, label: id, title: null, status: null, horizons: [], path: null, url: null, ...extra };
}

describe("defaultNode", () => {
  it("is the item of the current branch's issue locally", () => {
    const dashboard = fixture();
    expect(defaultNode(dashboard, indexGraph(dashboard.graph))).toBe("US-04");
  });

  it("is the current epic in a snapshot or without an item", () => {
    const snapshot = fixture((d) => (d.generated.mode = "snapshot"));
    expect(defaultNode(snapshot, indexGraph(snapshot.graph))).toBe("E3");
    const develop = fixture((d) => (d.status.branch.issue = null));
    expect(defaultNode(develop, indexGraph(develop.graph))).toBe("E3");
  });

  it("falls back to the first item, then the first node", () => {
    const noEpic = fixture((d) => {
      d.generated.mode = "snapshot";
      d.status.roadmap.epic = null;
    });
    expect(defaultNode(noEpic, indexGraph(noEpic.graph))).toBe(noEpic.items[0]?.id);
    const empty = fixture((d) => {
      d.generated.mode = "snapshot";
      d.status.roadmap.epic = null;
      d.items = [];
      d.graph = { nodes: [], edges: [] };
    });
    expect(defaultNode(empty, indexGraph(empty.graph))).toBeNull();
  });
});

describe("filters", () => {
  it("hide files and deprecated nodes by default; nodes without horizons pass", () => {
    expect(passes(node("file:x", "file"), DEFAULTS)).toBe(false);
    expect(passes(node("FR-91", "requirement", { status: "deprecated (→ FR-90)" }), DEFAULTS)).toBe(false);
    expect(passes(node("ADR-0002", "adr", { status: "superseded" }), DEFAULTS)).toBe(false);
    expect(passes(node("ADR-0003", "adr", { status: "rejected" }), { ...DEFAULTS, all: true })).toBe(true);
    const only = { ...DEFAULTS, horizons: ["Next"] as const };
    expect(passes(node("issue:9", "issue"), only)).toBe(true);
    expect(passes(node("US-04", "item", { horizons: ["Now"] }), only)).toBe(false);
    expect(passes(node("FR-90", "requirement", { horizons: ["Now", "Next"] }), only)).toBe(true);
  });
});

describe("retired", () => {
  it("holds deprecated, superseded and rejected statuses only", () => {
    for (const status of ["deprecated (→ FR-90)", "Superseded", "rejected"]) expect(retired(status)).toBe(true);
    for (const status of ["accepted", "dropped", null]) expect(retired(status)).toBe(false);
  });
});

describe("neighbourhood", () => {
  const index = indexGraph(fixture().graph);

  it("holds the node and its neighbours one step away", () => {
    const shown = neighbourhood(index, "US-04", 1, DEFAULTS);
    expect(ids(shown.nodes)).toEqual(["ADR-0001", "CR-001", "FR-90", "T-05", "US-04", "US-06", "issue:4"]);
    expect(shown.nodes[0]).toMatchObject({ id: "US-04", rank: 0 });
    expect(shown.edges).toContainEqual({ kind: "after", source: "T-05", target: "US-04" });
    expect(shown.edges.every((edge) => shown.nodes.some((n) => n.id === edge.source))).toBe(true);
  });

  it("reaches two steps on demand", () => {
    const shown = neighbourhood(index, "US-04", 2, DEFAULTS);
    expect(ids(shown.nodes)).toContain("pr:30");
    expect(shown.nodes.find((n) => n.id === "pr:30")?.rank).toBe(2);
  });

  it("counts the neighbours the filters hide and never hides the selection", () => {
    const shown = neighbourhood(index, "FR-91", 1, { ...DEFAULTS, types: ["item"] });
    expect(ids(shown.nodes)).toEqual(["FR-91"]);
    expect(shown.hidden).toBe(2);
  });

  it("is empty for an unknown node", () => {
    expect(neighbourhood(index, "FR-99", 1, DEFAULTS)).toEqual({ nodes: [], edges: [], hidden: 0 });
  });
});

describe("trace", () => {
  const index = indexGraph(fixture().graph);

  it("runs downstream from a requirement to the files", () => {
    const shown = trace(index, "FR-90", false);
    expect(ids(shown?.nodes ?? [])).toEqual(
      ["ADR-0001", "FR-90", "file:scripts/formulas.py", "pr:10", "pr:11", "spec:004-edit-formulas", "spec:004-edit-more"].sort(),
    );
    expect(shown?.nodes.map((n) => n.rank)).toEqual([0, 1, 2, 2, 3, 3, 4]);
  });

  it("runs upstream from a file to its requirement", () => {
    const shown = trace(index, "file:scripts/formulas.py", false);
    expect(ids(shown?.nodes ?? [])).toEqual(["ADR-0001", "FR-90", "file:scripts/formulas.py", "pr:10", "spec:004-edit-formulas"].sort());
  });

  it("leaves out deprecated nodes unless all are shown", () => {
    const graph = {
      nodes: [node("FR-1", "requirement", { status: "deprecated" }), node("ADR-1", "adr")],
      edges: [{ kind: "cites", source: "ADR-1", target: "FR-1" } as GraphEdge],
    };
    expect(ids(trace(indexGraph(graph), "ADR-1", false)?.nodes ?? [])).toEqual(["ADR-1"]);
    expect(ids(trace(indexGraph(graph), "ADR-1", true)?.nodes ?? [])).toEqual(["ADR-1", "FR-1"]);
  });

  it("does not start at an item or an issue", () => {
    expect(trace(index, "US-04", false)).toBeNull();
    expect(trace(index, "issue:4", false)).toBeNull();
  });

  it("collapses more than the limit of files of one pull request", () => {
    const count = FILE_LIMIT + 1;
    const files = Array.from({ length: count }, (_, i) => node(`file:f${i}`, "file", { path: `src/f${i}.ts` }));
    const graph = {
      nodes: [node("spec:1", "spec"), node("pr:1", "pull-request"), node("pr:2", "pull-request"), ...files],
      edges: [
        { kind: "pull-request", source: "spec:1", target: "pr:1" },
        { kind: "pull-request", source: "spec:1", target: "pr:2" },
        ...files.map((file) => ({ kind: "file", source: "pr:1", target: file.id })),
        { kind: "file", source: "pr:2", target: "file:f0" },
      ] as GraphEdge[],
    };
    const shown = trace(indexGraph(graph), "spec:1", false);
    const group = shown?.nodes.find((n) => n.id === "files:pr:1");
    expect(group).toMatchObject({ type: "files", label: String(count - 1), rank: 4 });
    expect(group?.files).toHaveLength(count - 1);
    expect(ids(shown?.nodes ?? [])).toContain("file:f0");
    expect(shown?.edges).toContainEqual({ kind: "file", source: "pr:1", target: "files:pr:1" });
    expect(shown?.edges).toContainEqual({ kind: "file", source: "pr:2", target: "file:f0" });
  });

  it("makes no group when a large pull request has no file left to collapse", () => {
    const files = Array.from({ length: FILE_LIMIT + 1 }, (_, i) => node(`file:f${i}`, "file"));
    const graph = {
      nodes: [node("spec:1", "spec"), node("pr:1", "pull-request"), node("pr:2", "pull-request"), node("pr:3", "pull-request"), ...files],
      edges: [
        { kind: "pull-request", source: "spec:1", target: "pr:1" },
        { kind: "pull-request", source: "spec:1", target: "pr:2" },
        { kind: "pull-request", source: "spec:1", target: "pr:3" },
        ...files.map((file) => ({ kind: "file", source: "pr:1", target: file.id })),
        // Two small pull requests between them keep every file of pr:1 as a node of its own.
        ...files.map((file, i) => ({ kind: "file", source: i % 2 ? "pr:2" : "pr:3", target: file.id })),
      ] as GraphEdge[],
    };
    const shown = trace(indexGraph(graph), "spec:1", false);
    expect(shown?.nodes.some((n) => n.type === "files")).toBe(false);
    expect(shown?.nodes.filter((n) => n.type === "file")).toHaveLength(FILE_LIMIT + 1);
  });
});

describe("search and details", () => {
  const dashboard: Dashboard = fixture();
  const index = indexGraph(dashboard.graph);

  it("finds by ID prefix first, then label and title", () => {
    expect(searchNodes(index, "")).toEqual([]);
    expect(searchNodes(index, "fr-9").map((n) => n.id)).toEqual(["FR-90", "FR-91", "NFR-90"]);
    expect(searchNodes(index, "formulas", 50).map((n) => n.id)).toContain("US-04");
    expect(searchNodes(index, "a", 3)).toHaveLength(3);
  });

  it("lists the files of merged and open pull requests", () => {
    expect(pullRequestFiles(dashboard, "pr:10")).toEqual(dashboard.merged.find((m) => m.pull_request === 10)?.files);
    expect(pullRequestFiles(dashboard, "pr:30")).toEqual(dashboard.github.pull_requests.find((p) => p.number === 30)?.files);
    expect(pullRequestFiles(dashboard, "pr:999")).toEqual([]);
  });

  it("groups the neighbours by edge kind and direction", () => {
    const groups = neighbours(index, "ADR-0001");
    expect(groups[0]).toMatchObject({ kind: "cites", direction: "out" });
    expect(groups.find((g) => g.direction === "in")?.nodes.map((n) => n.id)).toContain("US-04");
    expect(neighbours(index, "FR-99")).toEqual([]);
  });

  it("indexes every node of the contract", () => {
    expect(indexGraph(dashboard.graph).nodes.size).toBe(dashboard.graph.nodes.length);
  });
});
