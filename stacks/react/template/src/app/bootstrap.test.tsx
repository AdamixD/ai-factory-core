import { screen } from "@testing-library/react";
import { afterEach, describe, expect, it, vi } from "vitest";
import { bootstrap } from "./bootstrap";

describe("bootstrap", () => {
  afterEach(() => {
    document.body.innerHTML = "";
    vi.restoreAllMocks();
  });

  it("mounts the app when the mocks start", async () => {
    const container = document.body.appendChild(document.createElement("div"));
    await bootstrap(container, () => Promise.resolve());
    expect(await screen.findByRole("table", { name: "Tasks" })).toBeInTheDocument();
  });

  it("shows an error instead of a blank page when the mocks fail", async () => {
    const log = vi.spyOn(console, "error").mockImplementation(() => {});
    const container = document.body.appendChild(document.createElement("div"));
    await bootstrap(container, () => Promise.reject(new Error("Service worker registration failed")));
    const alert = await screen.findByRole("alert");
    expect(alert).toHaveTextContent("The mock API did not start");
    expect(alert).toHaveTextContent("Service worker registration failed");
    expect(alert).toHaveTextContent("VITE_API_MOCKING=disabled");
    expect(log).toHaveBeenCalled();
  });
});
