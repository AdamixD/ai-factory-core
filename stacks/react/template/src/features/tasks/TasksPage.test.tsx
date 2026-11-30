import { render, screen, within } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { HttpResponse, http } from "msw";
import { describe, expect, it } from "vitest";
import { server } from "@/mocks/node";
import { TasksPage } from "./TasksPage";

describe("TasksPage", () => {
  it("lists tasks from the API", async () => {
    render(<TasksPage />);
    const list = await screen.findByRole("list", { name: "Tasks" });
    expect(within(list).getAllByRole("listitem")).toHaveLength(2);
  });

  it("validates the title before sending", async () => {
    render(<TasksPage />);
    await screen.findByRole("list", { name: "Tasks" });
    await userEvent.click(screen.getByRole("button", { name: "Add task" }));
    expect(screen.getByRole("alert")).toHaveTextContent("Enter a title");
  });

  it("adds a task", async () => {
    render(<TasksPage />);
    await screen.findByRole("list", { name: "Tasks" });
    await userEvent.type(screen.getByLabelText("New task"), "Review the prototype");
    await userEvent.click(screen.getByRole("button", { name: "Add task" }));
    expect(await screen.findByText("Review the prototype")).toBeInTheDocument();
  });

  it("shows an error when loading fails", async () => {
    server.use(http.get("/api/tasks", () => HttpResponse.json({}, { status: 500 })));
    render(<TasksPage />);
    expect(await screen.findByRole("alert")).toHaveTextContent("could not be loaded");
  });
});
