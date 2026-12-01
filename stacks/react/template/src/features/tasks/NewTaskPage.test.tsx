import { screen, within } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { describe, expect, it } from "vitest";
import { seedTasks } from "@/mocks/data/seed";
import { renderApp } from "@/test/render";

// Reference form page: the form page block with validation, an API error and a successful save.
async function fill(user: ReturnType<typeof userEvent.setup>, title: string) {
  await user.type(await screen.findByLabelText("Title"), title);
  await user.click(screen.getByRole("combobox", { name: "Owner" }));
  await user.click(await screen.findByRole("option", { name: "Ewa Wiśniewska" }));
  await user.type(screen.getByLabelText("Due date"), "2026-12-24");
  await user.type(screen.getByLabelText("Estimate in hours"), "6");
}

describe("NewTaskPage", () => {
  it("summarises the errors of an empty form", async () => {
    const user = userEvent.setup();
    renderApp("/tasks/new");
    await user.click(await screen.findByRole("button", { name: "Create task" }));
    const summary = (await screen.findByRole("heading", { name: "There is a problem" })).parentElement as HTMLElement;
    expect(within(summary).getAllByRole("link").map((link) => link.textContent)).toEqual([
      "Enter a title",
      "Select an owner",
      "Enter a due date",
      "Enter the estimate in hours",
    ]);
  });

  it("shows a duplicate title from the API on the title field", async () => {
    const user = userEvent.setup();
    renderApp("/tasks/new");
    await fill(user, seedTasks()[0]?.title ?? "");
    await user.click(screen.getByRole("button", { name: "Create task" }));
    expect(await screen.findByRole("link", { name: "A task with this title already exists" })).toBeInTheDocument();
    expect(screen.getByLabelText("Estimate in hours")).toHaveValue("6");
  });

  it("creates the task and returns to the list", async () => {
    const user = userEvent.setup();
    renderApp("/tasks/new");
    await fill(user, "Prepare the launch checklist");
    await user.click(screen.getByRole("button", { name: "Create task" }));
    expect(await screen.findByRole("table", { name: "Tasks" })).toBeInTheDocument();
    expect(await screen.findByText("Task created")).toBeInTheDocument();
    expect(await screen.findByText("121 rows")).toBeInTheDocument();
  });
});
