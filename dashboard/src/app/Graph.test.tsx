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

  it("goes two steps away from the URL", async () => {
    const { unmount } = show("/graph");
    expect(await canvasNodes()).not.toContain("pr:30");
    unmount();
    show("/graph?depth=2");
    expect(await canvasNodes()).toContain("pr:30");
    expect(within(shownList()).getByRole("button", { name: /^Select PR #30/ }).closest("li")).toHaveTextContent("2 steps away");
  });

  it("selects a node from the list, the canvas and the search", async () => {
    show("/graph");
    await screen.findByTestId("canvas");
    await userEvent.click(within(shownList()).getByRole("button", { name: /^Select FR-90/ }));
    expect(await screen.findByTestId("canvas")).toHaveAttribute("data-selected", "FR-90");
    await userEvent.click(screen.getByRole("button", { name: "canvas ADR-0001" }));
    expect(screen.getByTestId("canvas")).toHaveAttribute("data-selected", "ADR-0001");
    await userEvent.type(screen.getByRole("searchbox", { name: "Find a node" }), "formulas.py");
    const results = screen.getByRole("list", { name: "Find a node" });
    await userEvent.click(within(results).getByRole("button", { name: /formulas\.py/ }));
    expect(screen.getByTestId("canvas")).toHaveAttribute("data-selected", "file:scripts/formulas.py");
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

  it("explains that a trace does not start at an item", async () => {
    show("/graph?view=trace");
    expect(await screen.findByText("A trace starts elsewhere")).toBeInTheDocument();
    // The view switch comes first, then the empty state's own action.
    const [, action] = screen.getAllByRole("button", { name: "Neighbourhood" });
    await userEvent.click(action as HTMLElement);
    expect(await screen.findByTestId("canvas")).toHaveAttribute("data-mode", "neighbourhood");
  });

  it("names an unknown node and opens the default one", async () => {
    show("/graph?node=FR-99");
    expect(await screen.findByText("This node is not in the graph")).toBeInTheDocument();
    expect(screen.getByText(/FR-99 is not in this repository's graph/)).toBeInTheDocument();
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
