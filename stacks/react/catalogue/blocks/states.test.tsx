import { createMemoryHistory, createRootRoute, createRoute, createRouter, Outlet, RouterProvider } from "@tanstack/react-router";
import { render, screen } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { describe, expect, it } from "vitest";
import { LocaleProvider } from "./i18n";
import { ErrorState, NotFound, RouteError, RoutePending } from "./states";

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

describe("ErrorState", () => {
  it("says only that the data could not be loaded by default (UX-STATE-04, UX-TEXT-02)", () => {
    render(
      <LocaleProvider locale="en">
        <ErrorState onRetry={() => undefined} />
      </LocaleProvider>,
    );
    expect(screen.getByRole("alert")).toHaveTextContent("The data could not be loaded.");
    expect(screen.getByRole("alert")).not.toHaveTextContent(/filter/i);
  });

  it("says it in Polish, without filters, with the Polish dictionary", () => {
    render(
      <LocaleProvider locale="pl">
        <ErrorState onRetry={() => undefined} />
      </LocaleProvider>,
    );
    expect(screen.getByRole("alert")).toHaveTextContent("Nie udało się wczytać danych.");
    expect(screen.getByRole("alert")).not.toHaveTextContent(/filtr/i);
  });
});
