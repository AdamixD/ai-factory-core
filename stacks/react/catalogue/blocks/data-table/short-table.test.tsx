import { createMemoryHistory, createRootRoute, createRoute, createRouter, Outlet, RouterProvider } from "@tanstack/react-router";
import { cleanup, render, screen, waitFor, within } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { GitCompareIcon } from "lucide-react";
import { type ReactNode, useState } from "react";
import { describe, expect, it, vi } from "vitest";
import { Button } from "@/components/ui/button";
import { LocaleProvider } from "../i18n";
import { EmptyState } from "../states";
import { DataTable, type ShortSelection, SHORT_MODE_LIMIT, type StatusOptions, statusColumn, textColumn } from ".";

// The short mode of the data table (ai-factory-core #151, UX-TABLE-02, UX-TABLE-06,
// UX-TABLE-07, UX-ACT-04, UX-ACT-05): every row, local sorting, the UX states, and a selection
// of at most `max` rows for one link.

type Status = "draft" | "approved";
interface Version {
  id: string;
  version: string;
  status: Status;
  author: string;
}

const statuses: StatusOptions<Status> = { draft: { label: "Draft", tone: "neutral" }, approved: { label: "Approved", tone: "success" } };
const versions: Version[] = [
  { id: "v2", version: "Version 2", status: "approved", author: "Ewa" },
  { id: "v4", version: "Version 4", status: "draft", author: "Adam" },
  { id: "v1", version: "Version 1", status: "approved", author: "Ola" },
  { id: "v3", version: "Version 3", status: "draft", author: "Jan" },
];
const columns = [
  textColumn<Version>("version", "Version", { variant: "strong" }),
  statusColumn<Version, Status>("status", "Status", { options: statuses }),
  textColumn<Version>("author", "Changed by"),
];
const getRowId = (row: Version) => row.id;
const rowLabel = (row: Version) => row.version;
const compare = (rows: Version[]) => `/versions/compare?left=${rows[0]?.id}&right=${rows[1]?.id}`;
const pickTwo: ShortSelection<Version> = { max: 2, action: { label: "Compare", icon: GitCompareIcon, min: 2, href: compare } };

function Short({
  data = versions,
  loading,
  selection,
  error,
  onRetry,
}: { data?: Version[]; loading?: boolean; selection?: ShortSelection<Version>; error?: boolean; onRetry?: () => void }) {
  return (
    <DataTable
      mode="short"
      label="Versions"
      data={loading ? undefined : data}
      columns={columns}
      getRowId={getRowId}
      rowLabel={rowLabel}
      empty={<EmptyState title="No versions yet" />}
      error={error}
      onRetry={onRetry}
      selection={selection}
    />
  );
}

async function show(table: ReactNode, locale: "en" | "pl" = "en") {
  const root = createRootRoute({ component: () => <Outlet /> });
  const page = createRoute({ getParentRoute: () => root, path: "/", component: () => <>{table}</> });
  const target = createRoute({ getParentRoute: () => root, path: "/versions/compare", component: () => <p>Comparison</p> });
  const router = createRouter({ routeTree: root.addChildren([page, target]), history: createMemoryHistory({ initialEntries: ["/"] }) });
  render(
    <LocaleProvider locale={locale}>
      <RouterProvider router={router} />
    </LocaleProvider>,
  );
  await screen.findByRole("table", { name: "Versions" });
  return router;
}

const bodyRows = () => within(screen.getByRole("table", { name: "Versions" })).getAllByRole("row").slice(1);
const firstCells = () => bodyRows().map((row) => within(row).getAllByRole("cell")[0]?.textContent);
const box = (name: string) => screen.getByRole("checkbox", { name: `Select ${name}` });
const isDisabled = (element: HTMLElement) => element.hasAttribute("disabled") || element.getAttribute("aria-disabled") === "true";

describe("DataTable in short mode with a selection", () => {
  it("disables the unticked rows at the maximum and says why next to the action", async () => {
    const user = userEvent.setup();
    await show(<Short selection={pickTwo} />);
    const hint = screen.getByText("Select 2 · 0 of 2 selected");
    expect(hint).toHaveAttribute("aria-live", "polite");
    const action = screen.getByRole("button", { name: "Compare" });
    expect(isDisabled(action)).toBe(true);
    expect(action).toHaveAttribute("aria-describedby", hint.id);
    expect(screen.queryByRole("checkbox", { name: /all/i })).not.toBeInTheDocument();

    await user.click(box("Version 2"));
    expect(screen.getByText("Select 2 · 1 of 2 selected")).toBeInTheDocument();
    expect(screen.getByRole("button", { name: "Compare" })).toBeInTheDocument();
    await user.click(box("Version 4"));
    expect(screen.getByText("Select 2 · 2 of 2 selected")).toBeInTheDocument();
    expect(screen.getByRole("link", { name: "Compare" })).toBeInTheDocument();
    for (const name of ["Version 1", "Version 3"]) {
      expect(isDisabled(box(name))).toBe(true);
      expect(box(name)).toHaveAttribute("aria-describedby", hint.id);
    }
    expect(isDisabled(box("Version 2"))).toBe(false);
    await user.click(box("Version 1"));
    expect(box("Version 1")).not.toBeChecked();

    await user.click(box("Version 4"));
    expect(screen.getByText("Select 2 · 1 of 2 selected")).toBeInTheDocument();
    expect(isDisabled(screen.getByRole("button", { name: "Compare" }))).toBe(true);
    for (const name of ["Version 1", "Version 3", "Version 4"]) expect(isDisabled(box(name))).toBe(false);
  });

  it("opens the action's link with the ticked rows in table order", async () => {
    const user = userEvent.setup();
    const router = await show(<Short selection={pickTwo} />);
    await user.click(box("Version 1"));
    await user.click(box("Version 3"));
    // Data order: Version 1 before Version 3.
    expect(screen.getByRole("link", { name: "Compare" })).toHaveAttribute("href", "/versions/compare?left=v1&right=v3");
    await user.click(screen.getByRole("button", { name: /Version/ }));
    await user.click(screen.getByRole("button", { name: /Version/ }));
    expect(screen.getByRole("columnheader", { name: /Version/ })).toHaveAttribute("aria-sort", "descending");
    const link = screen.getByRole("link", { name: "Compare" });
    expect(link).toHaveAttribute("href", "/versions/compare?left=v3&right=v1");
    await user.click(link);
    expect(await screen.findByText("Comparison")).toBeInTheDocument();
    expect(router.state.location.pathname).toBe("/versions/compare");
    expect(router.state.location.search).toEqual({ left: "v3", right: "v1" });
  });

  it("says Select 1 to 3 and links from one ticked row", async () => {
    const user = userEvent.setup();
    const href = vi.fn((rows: Version[]) => `/versions/compare?left=${rows.map((row) => row.id).join(",")}`);
    await show(<Short selection={{ max: 3, action: { label: "Compare", href } }} />);
    expect(screen.getByText("Select 1 to 3 · 0 of 3 selected")).toBeInTheDocument();
    await user.click(box("Version 4"));
    expect(screen.getByRole("link", { name: "Compare" })).toHaveAttribute("href", "/versions/compare?left=v4");
    await user.click(box("Version 2"));
    await user.click(box("Version 1"));
    expect(screen.getByText("Select 1 to 3 · 3 of 3 selected")).toBeInTheDocument();
    expect(isDisabled(box("Version 3"))).toBe(true);
    expect(href).toHaveBeenLastCalledWith([versions[0], versions[1], versions[2]]);
  });

  it("draws the action as a secondary button unless it is the page's one primary action (UX-ACT-01)", async () => {
    const user = userEvent.setup();
    await show(<Short selection={pickTwo} />);
    expect(screen.getByRole("button", { name: "Compare" })).not.toHaveClass("bg-primary");
    expect(screen.getByRole("button", { name: "Compare" })).toHaveClass("border-border");
    await user.click(box("Version 2"));
    await user.click(box("Version 4"));
    expect(screen.getByRole("link", { name: "Compare" })).not.toHaveClass("bg-primary");
    expect(screen.getByRole("link", { name: "Compare" })).toHaveClass("border-border");
    cleanup();

    await show(<Short selection={{ max: 2, action: { ...pickTwo.action, primary: true } }} />);
    expect(screen.getByRole("button", { name: "Compare" })).toHaveClass("bg-primary");
    await user.click(box("Version 2"));
    await user.click(box("Version 4"));
    expect(screen.getByRole("link", { name: "Compare" })).toHaveClass("bg-primary");
  });

  it("says the hint, the count and the checkbox names in Polish", async () => {
    const user = userEvent.setup();
    await show(<Short selection={pickTwo} />, "pl");
    expect(screen.getByText("Zaznacz 2 · Zaznaczono 0 z 2")).toBeInTheDocument();
    expect(screen.getByText("Zaznaczenie")).toBeInTheDocument();
    await user.click(screen.getByRole("checkbox", { name: "Zaznacz: Version 2" }));
    expect(screen.getByText("Zaznacz 2 · Zaznaczono 1 z 2")).toBeInTheDocument();
  });

  it("drops a ticked row that leaves the data", async () => {
    const user = userEvent.setup();
    function Changing() {
      const [data, setData] = useState(versions);
      return (
        <>
          <Button variant="outline" onClick={() => setData((rows) => rows.filter((row) => row.id !== "v2"))}>
            Remove version 2
          </Button>
          <Short data={data} selection={pickTwo} />
        </>
      );
    }
    await show(<Changing />);
    await user.click(box("Version 2"));
    await user.click(box("Version 4"));
    expect(screen.getByRole("link", { name: "Compare" })).toBeInTheDocument();
    await user.click(screen.getByRole("button", { name: "Remove version 2" }));
    expect(screen.getByText("Select 2 · 1 of 2 selected")).toBeInTheDocument();
    expect(isDisabled(screen.getByRole("button", { name: "Compare" }))).toBe(true);
    expect(isDisabled(box("Version 1"))).toBe(false);
    await user.click(box("Version 1"));
    expect(screen.getByRole("link", { name: "Compare" })).toHaveAttribute("href", "/versions/compare?left=v4&right=v1");
  });

  it("keeps the action disabled while loading, after a failure and with fewer rows than min", async () => {
    const user = userEvent.setup();
    await show(<Short loading selection={pickTwo} />);
    expect(isDisabled(screen.getByRole("button", { name: "Compare" }))).toBe(true);
    expect(screen.queryByRole("checkbox")).not.toBeInTheDocument();
    expect(screen.getByText("Select 2 · 0 of 2 selected")).toBeInTheDocument();
    cleanup();

    await show(<Short error selection={pickTwo} />);
    expect(isDisabled(screen.getByRole("button", { name: "Compare" }))).toBe(true);
    expect(screen.queryByRole("checkbox")).not.toBeInTheDocument();
    cleanup();

    await show(<Short data={[versions[0] as Version]} selection={pickTwo} />);
    await user.click(box("Version 2"));
    expect(screen.getByText("Select 2 · 1 of 2 selected")).toBeInTheDocument();
    expect(isDisabled(screen.getByRole("button", { name: "Compare" }))).toBe(true);
    expect(screen.queryByRole("link")).not.toBeInTheDocument();
  });
});

describe("DataTable in short mode", () => {
  it("shows every row of a short table without a toolbar, selection or paging", async () => {
    await show(<Short />);
    expect(bodyRows()).toHaveLength(4);
    expect(screen.queryByRole("searchbox")).not.toBeInTheDocument();
    expect(screen.queryByRole("checkbox")).not.toBeInTheDocument();
    expect(screen.queryByRole("button", { name: "View" })).not.toBeInTheDocument();
    expect(screen.queryByRole("button", { name: "Next page" })).not.toBeInTheDocument();
    expect(screen.queryByRole("toolbar")).not.toBeInTheDocument();
    expect(screen.queryByText(/rows$/)).not.toBeInTheDocument();
    expect(screen.queryByText(/^Page /)).not.toBeInTheDocument();
  });

  it("sorts a short table ascending first without changing the address", async () => {
    const user = userEvent.setup();
    const router = await show(<Short />);
    const before = router.state.location.href;
    expect(firstCells()).toEqual(["Version 2", "Version 4", "Version 1", "Version 3"]);
    await user.click(screen.getByRole("button", { name: /Version/ }));
    expect(screen.getByRole("columnheader", { name: /Version/ })).toHaveAttribute("aria-sort", "ascending");
    expect(firstCells()).toEqual(["Version 1", "Version 2", "Version 3", "Version 4"]);
    await user.click(screen.getByRole("button", { name: /Version/ }));
    expect(screen.getByRole("columnheader", { name: /Version/ })).toHaveAttribute("aria-sort", "descending");
    expect(firstCells()).toEqual(["Version 4", "Version 3", "Version 2", "Version 1"]);
    await user.click(screen.getByRole("button", { name: /Changed by/ }));
    expect(screen.getByRole("columnheader", { name: /Changed by/ })).toHaveAttribute("aria-sort", "ascending");
    expect(screen.getByRole("columnheader", { name: /Version/ })).not.toHaveAttribute("aria-sort");
    expect(router.state.location.href).toBe(before);
  });

  it("keeps the selection of a short table when it is sorted", async () => {
    const user = userEvent.setup();
    await show(<Short selection={pickTwo} />);
    await user.click(box("Version 3"));
    await user.click(box("Version 2"));
    await user.click(screen.getByRole("button", { name: /Version/ }));
    expect(box("Version 3")).toBeChecked();
    expect(box("Version 2")).toBeChecked();
    expect(screen.getByText("Select 2 · 2 of 2 selected")).toBeInTheDocument();
    expect(screen.getByRole("link", { name: "Compare" })).toHaveAttribute("href", "/versions/compare?left=v2&right=v3");
  });

  it("shows the loading, error and empty states of a short table", async () => {
    const user = userEvent.setup();
    await show(<Short loading />);
    expect(screen.getAllByRole("status")).toHaveLength(1);
    expect(screen.getByRole("status")).toHaveTextContent("Loading");
    expect(screen.getByRole("table", { name: "Versions" })).toHaveAttribute("aria-busy", "true");
    expect(bodyRows()).toHaveLength(3);
    cleanup();

    const onRetry = vi.fn();
    await show(<Short error onRetry={onRetry} />);
    const alert = screen.getByRole("alert");
    expect(alert).toHaveTextContent("The data could not be loaded.");
    expect(alert).not.toHaveTextContent(/search|filter/i);
    await user.click(screen.getByRole("button", { name: "Try again" }));
    expect(onRetry).toHaveBeenCalledOnce();
    cleanup();

    await show(<Short data={[]} />);
    expect(screen.getByText("No versions yet")).toBeInTheDocument();
  });

  it("reports a short table above the limit in development and still shows every row", async () => {
    const error = vi.spyOn(console, "error").mockImplementation(() => undefined);
    const many = Array.from({ length: SHORT_MODE_LIMIT + 1 }, (_, i) => ({ id: `v${i + 1}`, version: `Version ${i + 1}`, status: "draft" as const, author: "Ewa" }));
    await show(<Short data={many} />);
    expect(bodyRows()).toHaveLength(26);
    await waitFor(() => expect(error).toHaveBeenCalledWith(expect.stringContaining("short mode is limited to 25 rows")));
    error.mockClear();
    cleanup();
    await show(<Short />);
    expect(error).not.toHaveBeenCalled();
  });

  it("reports an invalid min or max in development", async () => {
    const user = userEvent.setup();
    const error = vi.spyOn(console, "error").mockImplementation(() => undefined);
    await show(<Short selection={{ max: 0, action: { label: "Compare", href: compare } }} />);
    await waitFor(() => expect(error).toHaveBeenCalledWith(expect.stringContaining("selection.max must be at least 1")));
    // Treated as max 1.
    expect(screen.getByText("Select 1 · 0 of 1 selected")).toBeInTheDocument();
    error.mockClear();
    cleanup();

    await show(<Short selection={{ max: 2, action: { label: "Compare", min: 3, href: compare } }} />);
    await waitFor(() => expect(error).toHaveBeenCalledWith(expect.stringContaining("selection.action.min must be between 1 and selection.max")));
    // Treated as min 2.
    expect(screen.getByText("Select 2 · 0 of 2 selected")).toBeInTheDocument();
    await user.click(box("Version 1"));
    await user.click(box("Version 2"));
    expect(screen.getByRole("link", { name: "Compare" })).toBeInTheDocument();
  });
});
