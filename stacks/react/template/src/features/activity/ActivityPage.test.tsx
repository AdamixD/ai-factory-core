import { screen, waitFor, within } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { describe, expect, it } from "vitest";
import { failNextActivity } from "@/mocks/handlers/activity";
import { renderApp } from "@/test/render";

// Reference server-mode table: the API filters and pages; the table keeps the state in the URL.
describe("ActivityPage", () => {
  it("asks the API for the filtered page", async () => {
    renderApp('/activity?action=%5B%22completed%22%5D&size=10');
    const table = await screen.findByRole("table", { name: "Activity" });
    await waitFor(() => expect(within(table).getAllByRole("row")).toHaveLength(11));
    for (const row of within(table).getAllByRole("row").slice(1)) expect(within(row).getByText("Completed")).toBeInTheDocument();
  });

  it("shows the error state and retries", async () => {
    failNextActivity();
    renderApp("/activity");
    await userEvent.click(await screen.findByRole("button", { name: "Try again" }));
    const table = screen.getByRole("table", { name: "Activity" });
    await waitFor(() => expect(within(table).getAllByRole("row")).toHaveLength(26));
  });
});
