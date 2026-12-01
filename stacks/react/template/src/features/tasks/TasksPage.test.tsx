import { screen, waitFor, within } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { describe, expect, it } from "vitest";
import { renderApp } from "@/test/render";

// Reference list page: the data table block in client mode over the mock API.
describe("TasksPage", () => {
  it("lists the tasks a page at a time inside the app shell", async () => {
    renderApp("/tasks");
    const table = await screen.findByRole("table", { name: "Tasks" });
    await waitFor(() => expect(within(table).getAllByRole("row")).toHaveLength(26));
    expect(screen.getByText("120 rows")).toBeInTheDocument();
    expect(screen.getByRole("heading", { level: 1, name: "Tasks" })).toBeInTheDocument();
    const current = screen.getAllByRole("link", { name: "Tasks" }).filter((link) => link.getAttribute("aria-current") === "page");
    expect(current).toHaveLength(2); // the sidebar item and the last breadcrumb mark the current page
  });

  it("restores the filters from the address", async () => {
    renderApp('/tasks?status=%5B%22done%22%5D&priority=%5B%22high%22%5D');
    const table = await screen.findByRole("table", { name: "Tasks" });
    await waitFor(() => expect(within(table).getAllByRole("row")[1]).toHaveTextContent(/TSK-/)); // loaded, not the skeleton
    for (const row of within(table).getAllByRole("row").slice(1)) {
      expect(within(row).getByText("Done")).toBeInTheDocument();
      expect(within(row).getByText("High")).toBeInTheDocument();
    }
  });

  it("marks the selected tasks as done and reports it", async () => {
    const user = userEvent.setup();
    renderApp("/tasks?status=%5B%22todo%22%5D");
    const [first] = await screen.findAllByRole("checkbox", { name: /^Select TSK-/ });
    await user.click(first as HTMLElement);
    const bar = await screen.findByRole("toolbar", { name: "Actions for the selected rows" });
    await user.click(within(bar).getByRole("button", { name: "Mark as done" }));
    expect(await screen.findByText("1 task marked as done")).toBeInTheDocument();
  });
});
