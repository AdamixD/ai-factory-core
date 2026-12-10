import { render, screen, within } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { describe, expect, it, vi } from "vitest";
import { Button } from "@/components/ui/button";
import type { Dashboard } from "@/domain/dashboard";
import type { Shown } from "@/features/graph/graph";
import { fixture } from "@/test/fixture";
import { App } from "./App";

// The graph tab (src/features/graph; spec 236, US-22) on the test document. jsdom has no canvas: the canvas is a list
// of the shown node IDs with a button per node that calls onSelect, as a tap on a node does.

vi.mock("@/features/graph/GraphCanvas", () => ({
  GraphCanvas: ({ shown, selected, mode, label, onSelect }: { shown: Shown; selected: string; mode: string; label: string; onSelect: (id: string) => void }) => (
    <ul data-testid="canvas" data-selected={selected} data-mode={mode} aria-label={label}>
      {shown.nodes.map((node) => (
        <li key={node.id}>
          <Button onClick={() => onSelect(node.id)}>{`canvas ${node.id}`}</Button>
        </li>
      ))}
    </ul>
  ),
}));

function show(path: string, dashboard: Dashboard = fixture()) {
  return render(<App initialPath={path} load={() => Promise.resolve(dashboard)} />);
}

/** Render on the hash history, as the application runs, so a test can read the URL it writes. */
function showInUrl(path: string, dashboard: Dashboard = fixture()) {
  window.location.hash = `#${path}`;
  return render(<App load={() => Promise.resolve(dashboard)} />);
}

/** The search of the current URL, decoded. */
const url = () => new URLSearchParams(decodeURIComponent(window.location.hash).split("?")[1] ?? "");

/** PR #10 with 45 more files, so the trace collapses its files into one node. */
const MANY = 45;
const manyFiles = fixture((d) => {
  const paths = Array.from({ length: MANY }, (_, i) => `src/gen/f${i}.ts`);
  for (const path of paths) {
    d.graph.nodes.push({ id: `file:${path}`, type: "file", label: path.split("/").pop() ?? path, title: path, status: null, horizons: [], path, url: null });
    d.graph.edges.push({ kind: "file", source: "pr:10", target: `file:${path}` });
  }
  d.merged.find((change) => change.pull_request === 10)?.files.push(...paths);
});

/** The node IDs the canvas shows. */
async function canvasNodes(): Promise<string[]> {
  const canvas = await screen.findByTestId("canvas");
  return within(canvas)
    .getAllByRole("button")
    .map((button) => button.textContent?.replace(/^canvas /, "") ?? "");
}

/** The list of shown nodes below the canvas. */
const shownList = () => screen.getByRole("region", { name: /^Shown nodes/ });

const details = () => screen.getAllByText((_, element) => element?.getAttribute("data-slot") === "card")[0] as HTMLElement;

describe("Graph", () => {
  it("opens locally on the roadmap item of the branch's issue", async () => {
    show("/graph");
    expect(await screen.findByRole("heading", { level: 1, name: "Graph" })).toBeInTheDocument();
    expect(await screen.findByTestId("canvas")).toHaveAttribute("data-selected", "US-04");
    expect(await canvasNodes()).toEqual(expect.arrayContaining(["US-04", "ADR-0001", "FR-90", "issue:4", "CR-001", "T-05", "US-06"]));
    expect(within(shownList()).getByRole("button", { name: /^Select US-04/ })).toHaveAttribute("aria-current", "true");
  });

  it("opens a snapshot on the current epic", async () => {
    show("/graph", fixture((d) => (d.generated.mode = "snapshot")));
    expect(await screen.findByTestId("canvas")).toHaveAttribute("data-selected", "E3");
  });

  it("hides deprecated nodes until the switch shows them", async () => {
    show("/graph?node=FR-90");
    expect(await canvasNodes()).not.toContain("FR-91");
    expect(screen.getByText(/The filters hide/)).toBeInTheDocument();
    await userEvent.click(screen.getByRole("switch", { name: "Show deprecated and superseded" }));
    expect(await canvasNodes()).toContain("FR-91");
    expect(within(shownList()).getByRole("button", { name: /^Select FR-91/ })).toBeInTheDocument();
  });

  it("hides files until the File type is on", async () => {
    show("/graph?node=pr:10");
    expect(await canvasNodes()).not.toContain("file:scripts/formulas.py");
    await userEvent.click(screen.getByRole("button", { name: "File" }));
    expect(await canvasNodes()).toContain("file:scripts/formulas.py");
  });

  it("goes two steps away with the depth switch and keeps it in the URL", async () => {
    showInUrl("/graph");
    expect(await canvasNodes()).not.toContain("pr:30");
    await userEvent.click(screen.getByRole("button", { name: "2 steps" }));
    expect(await canvasNodes()).toContain("pr:30");
    expect(url().get("depth")).toBe("2");
  });

  it("goes two steps away from the URL", async () => {
    const { unmount } = show("/graph");
    expect(await canvasNodes()).not.toContain("pr:30");
    unmount();
    show("/graph?depth=2");
    expect(await canvasNodes()).toContain("pr:30");
    expect(within(shownList()).getByRole("button", { name: /^Select PR #30/ }).closest("li")).toHaveTextContent("2 steps away");
  });

  it("selects a node from the list, the canvas and the search and names it in the URL", async () => {
    showInUrl("/graph");
    await screen.findByTestId("canvas");
    await userEvent.click(within(shownList()).getByRole("button", { name: /^Select FR-90/ }));
    expect(await screen.findByTestId("canvas")).toHaveAttribute("data-selected", "FR-90");
    expect(url().get("node")).toBe("FR-90");
    await userEvent.click(screen.getByRole("button", { name: "canvas ADR-0001" }));
    expect(screen.getByTestId("canvas")).toHaveAttribute("data-selected", "ADR-0001");
    expect(url().get("node")).toBe("ADR-0001");
    await userEvent.type(screen.getByRole("searchbox", { name: "Find a node" }), "formulas.py");
    const results = screen.getByRole("list", { name: "Find a node" });
    await userEvent.click(within(results).getByRole("button", { name: /formulas\.py/ }));
    expect(screen.getByTestId("canvas")).toHaveAttribute("data-selected", "file:scripts/formulas.py");
    expect(url().get("node")).toBe("file:scripts/formulas.py");
    expect(screen.queryByRole("list", { name: "Find a node" })).toBeNull();
  });

  it("moves through the search results with the keyboard and closes them", async () => {
    show("/graph");
    const box = await screen.findByRole("searchbox", { name: "Find a node" });
    await userEvent.type(box, "fr-9");
    const buttons = within(screen.getByRole("list", { name: "Find a node" })).getAllByRole("button");
    await userEvent.keyboard("{ArrowDown}");
    expect(buttons[0]).toHaveFocus();
    await userEvent.keyboard("{ArrowDown}");
    expect(buttons[1]).toHaveFocus();
    await userEvent.keyboard("{ArrowUp}{ArrowUp}");
    expect(box).toHaveFocus();
    await userEvent.keyboard("{Escape}");
    expect(box).toHaveValue("");
    expect(screen.queryByRole("list", { name: "Find a node" })).toBeNull();
    await userEvent.type(box, "fr-9");
    expect(screen.getByRole("list", { name: "Find a node" })).toBeInTheDocument();
    await userEvent.click(screen.getByRole("heading", { level: 1, name: "Graph" }));
    expect(screen.queryByRole("list", { name: "Find a node" })).toBeNull();
  });

  it("says when the search matches nothing", async () => {
    show("/graph");
    await userEvent.type(await screen.findByRole("searchbox", { name: "Find a node" }), "zzz");
    expect(screen.getByText("No node matches.")).toBeInTheDocument();
  });

  it("shows the details of an ADR with its neighbours by link", async () => {
    show("/graph?node=ADR-0001");
    await screen.findByTestId("canvas");
    const card = details();
    expect(within(card).getByText("Formulas as data")).toBeInTheDocument();
    expect(within(card).getByText("accepted")).toBeInTheDocument();
    const cites = within(card).getByRole("heading", { level: 3, name: /^Cites/ }).closest("section") as HTMLElement;
    expect(within(cites).getByRole("button", { name: /^Select FR-90/ })).toBeInTheDocument();
    const citedBy = within(card).getByRole("heading", { level: 3, name: /^Cited by/ }).closest("section") as HTMLElement;
    for (const id of ["FR-90", "US-04", "T-05", "PR #11"]) expect(within(citedBy).getByRole("button", { name: new RegExp(`^Select ${id}`) })).toBeInTheDocument();
    expect(within(card).getByRole("link", { name: "docs/adr/ADR-0001-formulas-as-data.md" })).toBeInTheDocument();
  });

  it("lists the files a merged pull request changed", async () => {
    show("/graph?node=pr:10");
    await screen.findByTestId("canvas");
    const card = details();
    expect(within(card).getByRole("heading", { level: 3, name: "Changed files (7)" })).toBeInTheDocument();
    expect(within(card).getByRole("link", { name: "scripts/formulas.py" })).toBeInTheDocument();
  });

  it("traces a requirement to the files", async () => {
    show("/graph?node=FR-90&view=trace");
    const canvas = await screen.findByTestId("canvas");
    expect(canvas).toHaveAttribute("data-mode", "trace");
    expect(await canvasNodes()).toEqual(expect.arrayContaining(["FR-90", "ADR-0001", "spec:004-edit-formulas", "pr:10", "file:scripts/formulas.py"]));
    expect(await canvasNodes()).not.toContain("FR-91");
    expect(canvas).toHaveAccessibleName(/^Trace of FR-90/);
  });

  it("lists the files of the collapsed node and keeps the group in the URL", async () => {
    showInUrl("/graph?node=FR-90&view=trace", manyFiles);
    expect(await canvasNodes()).toContain("files:pr:10");
    expect(await canvasNodes()).not.toContain("file:src/gen/f0.ts");
    await userEvent.click(screen.getByRole("button", { name: "canvas files:pr:10" }));
    const card = details();
    expect(within(card).getByRole("heading", { level: 2, name: "Files of PR #10 in the trace" })).toBeInTheDocument();
    expect(within(card).getByRole("link", { name: "src/gen/f0.ts" })).toBeInTheDocument();
    expect(within(card).getAllByRole("link")).toHaveLength(MANY + 1);
    expect(url().get("files")).toBe("pr:10");
    // Selecting a node clears the group.
    await userEvent.click(within(shownList()).getByRole("button", { name: /^Select ADR-0001/ }));
    expect(url().get("files")).toBeNull();
    expect(within(details()).getByRole("heading", { level: 2, name: "ADR-0001" })).toBeInTheDocument();
  });

  it("opens the group of the list and ignores a group outside the shown nodes", async () => {
    const { unmount } = show("/graph?node=FR-90&view=trace", manyFiles);
    await userEvent.click(await within(await screen.findByRole("region", { name: /^Shown nodes/ })).findByRole("button", { name: `${MANY + 1} files` }));
    expect(within(details()).getByRole("heading", { level: 2, name: "Files of PR #10 in the trace" })).toBeInTheDocument();
    unmount();
    show("/graph?node=FR-90&files=pr:10");
    await screen.findByTestId("canvas");
    expect(within(details()).getByRole("heading", { level: 2, name: "FR-90" })).toBeInTheDocument();
  });

  it("shows each node's status in the list and the status legend", async () => {
    show("/graph?node=ADR-0001");
    await screen.findByTestId("canvas");
    expect(within(shownList()).getByRole("button", { name: /^Select FR-90/ }).closest("li")).toHaveTextContent("accepted");
    const legend = screen.getByRole("list", { name: "Statuses by border" });
    for (const text of ["Accepted, done or merged", "Failing or blocked", "Deprecated, superseded or rejected"]) expect(within(legend).getByText(text)).toBeInTheDocument();
  });

  it("explains that a trace does not start at an item", async () => {
    show("/graph?view=trace");
    expect(await screen.findByText("A trace starts elsewhere")).toBeInTheDocument();
    await userEvent.click(screen.getByRole("button", { name: "Show the neighbourhood" }));
    expect(await screen.findByTestId("canvas")).toHaveAttribute("data-mode", "neighbourhood");
  });

  it("names an unknown node and opens the default one", async () => {
    show("/graph?node=FR-99");
    expect(await screen.findByText("This node is not in the graph")).toBeInTheDocument();
    expect(screen.getByText(/FR-99 is not in this repository's graph/)).toBeInTheDocument();
    // Only the search applies here.
    expect(screen.getByRole("searchbox", { name: "Find a node" })).toBeInTheDocument();
    expect(screen.queryByRole("switch")).toBeNull();
    expect(screen.queryByRole("button", { name: "Trace" })).toBeNull();
    await userEvent.click(screen.getByRole("button", { name: "Open the default node" }));
    expect(await screen.findByTestId("canvas")).toHaveAttribute("data-selected", "US-04");
  });

  it("speaks Polish", async () => {
    show("/graph");
    await userEvent.click(await screen.findByRole("button", { name: "PL, Polski" }));
    expect(await screen.findByRole("heading", { level: 1, name: "Graf" })).toBeInTheDocument();
    expect(screen.getByRole("switch", { name: "Pokaż wycofane i zastąpione" })).toBeInTheDocument();
  });
});

describe("Graph details: the execution card (spec 237)", () => {
  it("links an item with pull requests to its cards", async () => {
    show("/graph?node=US-04");
    expect(await screen.findByRole("link", { name: "Execution card of US-04" })).toHaveAttribute("href", "/delivery/execution?item=US-04");
  });

  it("links a pull request the dashboard knows to its card", async () => {
    show("/graph?node=pr:10");
    expect(await screen.findByRole("link", { name: "Execution card of #10" })).toHaveAttribute("href", "/delivery/execution?pr=10");
  });

  it("has no card link for another node", async () => {
    show("/graph?node=FR-90");
    expect(await screen.findByRole("heading", { level: 2, name: /FR-90/ })).toBeInTheDocument();
    expect(screen.queryByRole("link", { name: /^Execution card/ })).toBeNull();
  });
});
