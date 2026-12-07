import { createMemoryHistory, createRootRoute, createRoute, createRouter, Outlet, RouterProvider } from "@tanstack/react-router";
import { act, render, screen, waitFor, within } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import type { ReactNode } from "react";
import { describe, expect, it, vi } from "vitest";
import { Toaster } from "@/components/ui/toast";
import { LocaleProvider } from "../i18n";
import { routeSearch } from "../navigation";
import { EmptyState } from "../states";
import { DataTable, type DataTableProps, numberColumn, type StatusOptions, statusColumn, type TableQuery, tableSearch, textColumn } from ".";

// The data table block (spec 063 FR-003, SC-004, US2): URL state with defaults and fallbacks,
// client filtering, sorting and paging, server mode, selection and bulk actions.

type Status = "open" | "done";
interface Row {
  id: string;
  title: string;
  status: Status;
  hours: number;
}

const statuses: StatusOptions<Status> = { open: { label: "Open", tone: "info" }, done: { label: "Done", tone: "success" } };
const rows: Row[] = Array.from({ length: 60 }, (_, i) => ({
  id: String(i + 1),
  title: `Task ${String(i + 1).padStart(2, "0")}`,
  status: i % 3 === 0 ? "done" : "open",
  hours: (i * 7) % 40,
}));
const search = tableSearch({ filters: ["status"] });
const columns = [textColumn<Row>("title", "Title", { variant: "strong" }), statusColumn<Row, Status>("status", "Status", { options: statuses }), numberColumn<Row>("hours", "Hours")];
const filters = { status: { title: "Status", options: Object.entries(statuses).map(([value, s]) => ({ value, label: s.label })) } };

// The properties every paged mode shares (the short mode has no `search`).
function common(): Omit<Exclude<DataTableProps<Row, "status">, { mode: "short" }>, "mode" | "data" | "fetchPage"> {
  return { label: "Tasks", columns, search, getRowId: (row) => row.id, rowLabel: (row) => row.title, filters, empty: <EmptyState title="No tasks yet" /> };
}

async function show(table: ReactNode, url = "/", locale: "en" | "pl" = "en") {
  const root = createRootRoute({ component: () => <Outlet /> });
  const page = createRoute({ getParentRoute: () => root, path: "/", ...routeSearch(search), component: () => <>{table}</> });
  const router = createRouter({ routeTree: root.addChildren([page]), history: createMemoryHistory({ initialEntries: [url] }) });
  render(
    <LocaleProvider locale={locale}>
      <Toaster>
        <RouterProvider router={router} />
      </Toaster>
    </LocaleProvider>,
  );
  await screen.findByRole("table", { name: "Tasks" });
  return router;
}

const bodyRows = () => within(screen.getByRole("table", { name: "Tasks" })).getAllByRole("row").slice(1);
const searchOf = (router: Awaited<ReturnType<typeof show>>) => router.state.location.search as Record<string, unknown>;

describe("tableSearch", () => {
  it("fills the defaults", () => {
    expect(search.schema.parse({})).toEqual({ q: "", page: 1, size: 25, sort: "", status: [] });
  });

  it("falls back to the defaults on invalid values", () => {
    expect(search.schema.parse({ q: 5, page: -3, size: 33, sort: "drop table", status: "open" })).toEqual({
      q: "",
      page: 1,
      size: 25,
      sort: "",
      status: [],
    });
  });

  it("keeps valid values", () => {
    expect(search.schema.parse({ q: "a&b=c", page: "3", size: "50", sort: "-hours", status: ["done"] })).toEqual({
      q: "a&b=c",
      page: 3,
      size: 50,
      sort: "-hours",
      status: ["done"],
    });
  });
});

describe("DataTable in client mode", () => {
  it("shows the first page of 25 rows and the total", async () => {
    await show(<DataTable mode="client" data={rows} {...common()} />);
    expect(bodyRows()).toHaveLength(25);
    expect(screen.getByText("60 rows")).toBeInTheDocument();
    expect(screen.getByText("Page 1 of 3")).toBeInTheDocument();
  });

  it("restores filters, sorting and the page from the URL", async () => {
    await show(<DataTable mode="client" data={rows} {...common()} />, '/?status=%5B%22done%22%5D&sort=-hours&size=10&page=2');
    expect(screen.getByText("20 rows")).toBeInTheDocument();
    expect(screen.getByText("Page 2 of 2")).toBeInTheDocument();
    const hours = bodyRows().map((row) => Number(within(row).getAllByRole("cell")[2]?.textContent));
    expect(hours).toEqual([...hours].sort((a, b) => b - a));
    expect(screen.getByRole("columnheader", { name: /Hours/ })).toHaveAttribute("aria-sort", "descending");
  });

  it("writes sorting and paging to the URL", async () => {
    const user = userEvent.setup();
    const router = await show(<DataTable mode="client" data={rows} {...common()} />);
    await user.click(screen.getByRole("button", { name: /Title/ }));
    await waitFor(() => expect(searchOf(router).sort).toBe("title"));
    await user.click(screen.getByRole("button", { name: "Next page" }));
    await waitFor(() => expect(searchOf(router).page).toBe(2));
    expect(screen.getByText("Page 2 of 3")).toBeInTheDocument();
  });

  it("sorts every column ascending first, then descending", async () => {
    const user = userEvent.setup();
    const router = await show(<DataTable mode="client" data={rows} {...common()} />);
    await user.click(screen.getByRole("button", { name: /Hours/ }));
    await waitFor(() => expect(searchOf(router).sort).toBe("hours"));
    expect(screen.getByRole("columnheader", { name: /Hours/ })).toHaveAttribute("aria-sort", "ascending");
    await user.click(screen.getByRole("button", { name: /Hours/ }));
    await waitFor(() => expect(searchOf(router).sort).toBe("-hours"));
  });

  it("falls back from an unknown filter value and a page beyond the last", async () => {
    const router = await show(<DataTable mode="client" data={rows} {...common()} />, '/?status=%5B%22bogus%22%5D&page=99');
    await waitFor(() => expect(searchOf(router)).toEqual({}));
    expect(screen.getByText("Page 1 of 3")).toBeInTheDocument();
  });

  it("searches after typing stops and tells no results from an empty data set", async () => {
    const user = userEvent.setup();
    const router = await show(<DataTable mode="client" data={rows} {...common()} />);
    await user.type(screen.getByRole("searchbox", { name: "Search" }), "Task 0?");
    await waitFor(() => expect(searchOf(router).q).toBe("Task 0?"));
    expect(await screen.findByText("No results")).toBeInTheDocument();
    await user.click(screen.getByRole("button", { name: "Clear filters" }));
    await waitFor(() => expect(bodyRows()).toHaveLength(25));
  });

  it("searches without a history entry per keystroke, up to 200 characters", async () => {
    const user = userEvent.setup();
    const router = await show(<DataTable mode="client" data={rows} {...common()} />);
    const before = router.history.length;
    const field = screen.getByRole("searchbox", { name: "Search" });
    expect(field).toHaveAttribute("maxLength", "200");
    await user.type(field, "Task 1");
    await waitFor(() => expect(searchOf(router).q).toBe("Task 1"));
    expect(router.history.length).toBe(before);
    expect(search.schema.parse({ q: "x".repeat(201) }).q).toBe("");
  });

  it("counts the matching rows per filter value and resets every filter", async () => {
    const user = userEvent.setup();
    const router = await show(<DataTable mode="client" data={rows} {...common()} />);
    expect(screen.queryByRole("button", { name: /Reset/ })).not.toBeInTheDocument();
    const [filterButton] = screen.getAllByRole("button", { name: /^Status/ }); // the toolbar comes before the headers
    await user.click(filterButton as HTMLElement);
    const done = await screen.findByRole("menuitemcheckbox", { name: /Done/ });
    expect(done).toHaveTextContent("20"); // rows per value among the rows the other filters leave
    expect(screen.getByRole("menuitemcheckbox", { name: /Open/ })).toHaveTextContent("40");
    await user.click(done);
    await waitFor(() => expect(searchOf(router).status).toEqual(["done"]));
    await user.keyboard("{Escape}");
    await user.click(screen.getByRole("button", { name: /Reset/ }));
    await waitFor(() => expect(searchOf(router)).toEqual({}));
    expect(screen.getByText("60 rows")).toBeInTheDocument();
  });

  it("shows the empty state of an empty data set", async () => {
    await show(<DataTable mode="client" data={[]} {...common()} />);
    expect(screen.getByText("No tasks yet")).toBeInTheDocument();
  });

  it("shows a status with its label, never by colour alone", async () => {
    await show(<DataTable mode="client" data={rows.slice(0, 3)} {...common()} />);
    expect(within(bodyRows()[0] as HTMLElement).getByText("Done")).toBeInTheDocument();
  });

  it("shows the error state with a retry", async () => {
    const onRetry = vi.fn();
    await show(<DataTable mode="client" data={undefined} error onRetry={onRetry} {...common()} />);
    await userEvent.click(screen.getByRole("button", { name: "Try again" }));
    expect(onRetry).toHaveBeenCalled();
  });

  it("shows no row count and no paging after a failed load, and says the search and filters are kept", async () => {
    await show(<DataTable mode="client" data={undefined} error onRetry={() => undefined} {...common()} />, "/?q=report");
    expect(screen.getByRole("alert")).toHaveTextContent("The data could not be loaded. Your search and filters are kept.");
    expect(screen.queryByText(/\d+ rows?$/)).not.toBeInTheDocument();
    expect(screen.queryByText(/^Page \d+ of \d+$/)).not.toBeInTheDocument();
    expect(screen.queryByRole("button", { name: "Next page" })).not.toBeInTheDocument();
    expect(screen.queryByRole("combobox", { name: "Rows per page" })).not.toBeInTheDocument();
  });

  it("says in Polish that the search and filters are kept after a failed load", async () => {
    await show(<DataTable mode="client" data={undefined} error onRetry={() => undefined} {...common()} />, "/?q=report", "pl");
    expect(screen.getByRole("alert")).toHaveTextContent("Nie udało się wczytać danych. Wyszukiwanie i filtry zostały zachowane.");
    expect(screen.queryByText(/wierszy|wiersze|wiersz$/)).not.toBeInTheDocument();
  });
});

describe("DataTable in server mode", () => {
  it("asks for the page of the URL state and shows its rows", async () => {
    const fetchPage = vi.fn(async (query: TableQuery) => ({ rows: rows.slice(0, query.size), total: 240 }));
    await show(<DataTable mode="server" fetchPage={fetchPage} {...common()} />, '/?q=report&sort=-hours&page=3&size=10&status=%5B%22open%22%5D');
    await waitFor(() => expect(bodyRows()).toHaveLength(10));
    expect(fetchPage).toHaveBeenLastCalledWith({ q: "report", page: 3, size: 10, sort: { id: "hours", desc: true }, filters: { status: ["open"] } });
    expect(screen.getByText("Page 3 of 24")).toBeInTheDocument();
  });

  it("shows the loading state until the page arrives", async () => {
    let answer: (page: { rows: Row[]; total: number }) => void = () => undefined;
    const fetchPage = vi.fn(() => new Promise<{ rows: Row[]; total: number }>((resolve) => (answer = resolve)));
    await show(<DataTable mode="server" fetchPage={fetchPage} {...common()} />);
    expect(screen.getByText("Loading")).toHaveAttribute("role", "status"); // announced once
    expect(screen.getByRole("table", { name: "Tasks" })).toHaveAttribute("aria-busy", "true");
    answer({ rows: rows.slice(0, 25), total: 60 });
    await waitFor(() => expect(bodyRows()).toHaveLength(25));
    expect(screen.getByRole("table", { name: "Tasks" })).not.toHaveAttribute("aria-busy");
  });

  it("shows no row count and no paging until the page arrives (UX-STATE-03, UX-TABLE-02)", async () => {
    let answer: (page: { rows: Row[]; total: number }) => void = () => undefined;
    const fetchPage = vi.fn(() => new Promise<{ rows: Row[]; total: number }>((resolve) => (answer = resolve)));
    await show(<DataTable mode="server" fetchPage={fetchPage} {...common()} />);
    expect(screen.queryByText(/\d+ rows?$/)).not.toBeInTheDocument();
    expect(screen.queryByText(/^Page \d+ of \d+$/)).not.toBeInTheDocument();
    expect(screen.queryByRole("button", { name: "Next page" })).not.toBeInTheDocument();
    answer({ rows: rows.slice(0, 25), total: 60 });
    expect(await screen.findByText("60 rows")).toBeInTheDocument();
    expect(screen.getByText("Page 1 of 3")).toBeInTheDocument();
  });

  it("shows the error state and retries with the same query", async () => {
    const fetchPage = vi.fn().mockRejectedValueOnce(new Error("down")).mockResolvedValue({ rows: rows.slice(0, 25), total: 60 });
    await show(<DataTable mode="server" fetchPage={fetchPage} {...common()} />, "/?q=x");
    await userEvent.click(await screen.findByRole("button", { name: "Try again" }));
    await waitFor(() => expect(bodyRows()).toHaveLength(25));
    expect(fetchPage).toHaveBeenCalledTimes(2);
    expect(fetchPage.mock.calls[1]?.[0]).toMatchObject({ q: "x" });
  });
});

describe("selection and bulk actions", () => {
  it("runs a confirmed bulk action on the selected rows and reports it", async () => {
    const user = userEvent.setup();
    const run = vi.fn(async (selected: Row[]) => `${selected.length} tasks deleted`);
    await show(
      <DataTable
        mode="client"
        data={rows}
        {...common()}
        selection={{
          actions: [
            {
              label: "Delete",
              destructive: true,
              confirm: (selected) => ({ title: `Delete ${selected.length} tasks?`, description: "This cannot be undone.", confirmLabel: `Delete ${selected.length} tasks` }),
              run,
            },
          ],
        }}
      />,
    );
    await user.click(screen.getByRole("checkbox", { name: "Select Task 01" }));
    await user.click(screen.getByRole("checkbox", { name: "Select Task 02" }));
    const bar = screen.getByRole("toolbar", { name: "Actions for the selected rows" });
    expect(within(bar).getByText("2 selected")).toBeInTheDocument();
    await user.click(within(bar).getByRole("button", { name: "Delete" }));
    const dialog = await screen.findByRole("alertdialog", { name: "Delete 2 tasks?" });
    expect(run).not.toHaveBeenCalled();
    await user.click(within(dialog).getByRole("button", { name: "Delete 2 tasks" }));
    await waitFor(() => expect(run).toHaveBeenCalledWith([rows[0], rows[1]]));
    expect(await screen.findByText("2 tasks deleted")).toBeInTheDocument();
    await waitFor(() => expect(screen.queryByRole("toolbar", { name: "Actions for the selected rows" })).not.toBeInTheDocument());
  });

  it("reports a failed action by a toast and keeps the selection", async () => {
    const user = userEvent.setup();
    const run = vi.fn().mockRejectedValue(new Error("down"));
    await show(<DataTable mode="client" data={rows} {...common()} selection={{ actions: [{ label: "Mark done", run }] }} />);
    await user.click(screen.getByRole("checkbox", { name: "Select Task 01" }));
    const bar = screen.getByRole("toolbar", { name: "Actions for the selected rows" });
    await user.click(within(bar).getByRole("button", { name: "Mark done" }));
    expect(await screen.findByText("The action failed. Try again.")).toBeInTheDocument();
    expect(run).toHaveBeenCalledWith([rows[0]]);
    expect(within(bar).getByText("1 selected")).toBeInTheDocument();
    expect(within(bar).getByRole("button", { name: "Mark done" })).toBeEnabled();
  });

  it("keeps the confirmation open and says so when a confirmed action fails, without a second report", async () => {
    const user = userEvent.setup();
    const run = vi.fn().mockRejectedValueOnce(new Error("down")).mockResolvedValue("1 task deleted");
    await show(
      <DataTable
        mode="client"
        data={rows}
        {...common()}
        selection={{
          actions: [{ label: "Delete", destructive: true, confirm: () => ({ title: "Delete 1 task?", description: "This cannot be undone.", confirmLabel: "Delete 1 task" }), run }],
        }}
      />,
    );
    await user.click(screen.getByRole("checkbox", { name: "Select Task 01" }));
    await user.click(within(screen.getByRole("toolbar", { name: "Actions for the selected rows" })).getByRole("button", { name: "Delete" }));
    const dialog = await screen.findByRole("alertdialog", { name: "Delete 1 task?" });
    await user.click(within(dialog).getByRole("button", { name: "Delete 1 task" }));
    expect(await within(dialog).findByRole("alert")).toHaveTextContent("The action could not be completed. Try again or cancel.");
    expect(screen.queryByText("The action failed. Try again.")).not.toBeInTheDocument();
    expect(screen.getByRole("alertdialog", { name: "Delete 1 task?" })).toBeInTheDocument();
    expect(within(screen.getByRole("toolbar", { name: "Actions for the selected rows" })).getByText("1 selected")).toBeInTheDocument();
    await user.click(within(dialog).getByRole("button", { name: "Delete 1 task" })); // try again
    expect(await screen.findByText("1 task deleted")).toBeInTheDocument();
    await waitFor(() => expect(screen.queryByRole("alertdialog")).not.toBeInTheDocument());
    expect(run).toHaveBeenCalledTimes(2);
  });

  it("selects the whole page and clears the selection on a new query", async () => {
    const user = userEvent.setup();
    const router = await show(<DataTable mode="client" data={rows} {...common()} selection={{ actions: [] }} />);
    await user.click(screen.getByRole("checkbox", { name: "Select all rows on this page" }));
    expect(screen.getByText("25 of 60 rows selected")).toBeInTheDocument();
    await act(() => router.navigate({ to: "/", search: { page: 2 } as never }));
    await waitFor(() => expect(screen.getByText("60 rows")).toBeInTheDocument());
  });
});
