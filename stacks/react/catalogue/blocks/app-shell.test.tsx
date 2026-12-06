import { createMemoryHistory, createRootRoute, createRoute, createRouter, Outlet, RouterProvider } from "@tanstack/react-router";
import { render, screen } from "@testing-library/react";
import { BoxesIcon, ListTodoIcon } from "lucide-react";
import { describe, expect, it } from "vitest";
import { AppProviders, AppShell, type ShellAccount } from "./app-shell";

// The account menu of the app shell is optional (ai-factory-core spec 235): an application
// without users, such as core's dashboard, leaves it out and the sidebar has no footer.

function renderShell(account?: ShellAccount) {
  const root = createRootRoute({
    component: () => (
      <AppShell appName="Product" context={{ name: "Product", icon: BoxesIcon }} nav={[{ title: "Work", items: [{ title: "Tasks", to: "/", icon: ListTodoIcon }] }]} account={account}>
        <Outlet />
      </AppShell>
    ),
  });
  const page = createRoute({ getParentRoute: () => root, path: "/", component: () => <h1>Tasks</h1> });
  const router = createRouter({ routeTree: root.addChildren([page]), history: createMemoryHistory({ initialEntries: ["/"] }) });
  return render(
    <AppProviders locale="en">
      <RouterProvider router={router} />
    </AppProviders>,
  );
}

describe("account menu", () => {
  it("shows the signed-in user in the sidebar footer", async () => {
    const { container } = renderShell({ name: "Anna Nowak", email: "anna.nowak@example.com", initials: "AN" });
    expect(await screen.findByRole("heading", { name: "Tasks" })).toBeInTheDocument();
    expect(container.ownerDocument.querySelector('[data-sidebar="footer"]')).not.toBeNull();
    expect(screen.getByText("Anna Nowak")).toBeInTheDocument();
  });

  it("leaves the footer out without an account", async () => {
    const { container } = renderShell();
    expect(await screen.findByRole("heading", { name: "Tasks" })).toBeInTheDocument();
    expect(container.ownerDocument.querySelector('[data-sidebar="footer"]')).toBeNull();
  });
});
