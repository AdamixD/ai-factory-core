import { render, screen, within } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { HttpResponse, http } from "msw";
import { describe, expect, it } from "vitest";
import { server } from "@/mocks/node";
import { TasksPage } from "./TasksPage";

async function openForm() {
  render(<TasksPage />);
  await screen.findByRole("table", { name: "Tasks" });
  await userEvent.click(screen.getByRole("button", { name: "New task" }));
  return screen.findByRole("dialog", { name: "New task" });
}

describe("TasksPage", () => {
  it("lists tasks from the API", async () => {
    render(<TasksPage />);
    const table = await screen.findByRole("table", { name: "Tasks" });
    // a header row and one row per task
    expect(within(table).getAllByRole("row")).toHaveLength(3);
  });

  it("validates the title before sending", async () => {
    const dialog = await openForm();
    await userEvent.click(within(dialog).getByRole("button", { name: "Add task" }));
    expect(within(dialog).getByRole("alert")).toHaveTextContent("Enter a title");
    expect(within(dialog).getByLabelText("Title")).toHaveAttribute("aria-invalid", "true");
  });

  it("adds a task and closes the dialog", async () => {
    const dialog = await openForm();
    await userEvent.type(within(dialog).getByLabelText("Title"), "Review the prototype");
    await userEvent.click(within(dialog).getByRole("button", { name: "Add task" }));
    const table = screen.getByRole("table", { name: "Tasks" });
    expect(await within(table).findByText("Review the prototype")).toBeInTheDocument();
    expect(screen.queryByRole("dialog", { name: "New task" })).not.toBeInTheDocument();
  });

  it("shows an error when loading fails", async () => {
    server.use(http.get("/api/tasks", () => HttpResponse.json({}, { status: 500 })));
    render(<TasksPage />);
    expect(await screen.findByRole("alert")).toHaveTextContent("could not be loaded");
  });
});
