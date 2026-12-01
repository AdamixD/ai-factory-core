import { createMemoryHistory, createRootRoute, createRoute, createRouter, Outlet, RouterProvider } from "@tanstack/react-router";
import { render, screen } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { describe, expect, it } from "vitest";
import { LocaleProvider } from "./i18n";
import { NotFound, RouteError, RoutePending } from "./states";

// Route-level views of the states block (spec 063 FR-005, edge case "a route-level error thrown
// while loading": the error view, with retry, inside the shell).
describe("route views", () => {
  it("shows a loading error inside the shell and retries the route", async () => {
    let attempts = 0;
    const root = createRootRoute({
      component: () => (
        <div>
          <p>Shell</p>
          <Outlet />
        </div>
      ),
    });
    const page = createRoute({
      getParentRoute: () => root,
      path: "/",
      loader: () => {
        attempts += 1;
        if (attempts === 1) throw new Error("The service did not answer");
        return "loaded";
      },
      component: () => <h1>Report</h1>,
    });
    const router = createRouter({
      routeTree: root.addChildren([page]),
      history: createMemoryHistory({ initialEntries: ["/"] }),
      defaultErrorComponent: RouteError,
      defaultPendingComponent: RoutePending,
      defaultNotFoundComponent: NotFound,
    });
    render(
      <LocaleProvider locale="en">
        <RouterProvider router={router} />
      </LocaleProvider>,
    );
    expect(await screen.findByRole("alert")).toHaveTextContent("Something went wrong");
    expect(screen.getByText("Shell")).toBeInTheDocument();
    await userEvent.click(screen.getByRole("button", { name: "Try again" }));
    expect(await screen.findByRole("heading", { name: "Report" })).toBeInTheDocument();
    expect(attempts).toBe(2);
  });
});
