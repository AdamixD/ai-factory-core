import { render, screen } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { afterEach, describe, expect, it, vi } from "vitest";
import { Button } from "@/components/ui/button";
import { ModeToggle } from "@/components/ui/mode-toggle";
import { ThemeProvider, useTheme } from "@/components/ui/theme-provider";

// Colour mode of the catalogue (ai-factory-core ADR-0032): the choice applies to <html>, is
// kept for the session, and still applies when session storage refuses it.
function Probe() {
  const { theme, persisted } = useTheme();
  return <output aria-label="theme">{`${theme} ${persisted ? "kept" : "not kept"}`}</output>;
}

function renderApp() {
  return render(
    <ThemeProvider>
      <ModeToggle />
      <Probe />
    </ThemeProvider>,
  );
}

afterEach(() => {
  window.sessionStorage.clear();
  document.documentElement.classList.remove("dark");
});

describe("ThemeProvider", () => {
  it("switches to dark mode and keeps the choice for the session", async () => {
    renderApp();
    await userEvent.click(screen.getByRole("button", { name: "Switch to dark mode" }));
    expect(document.documentElement).toHaveClass("dark");
    expect(window.sessionStorage.getItem("ai-factory-theme")).toBe("dark");
    expect(screen.getByLabelText("theme")).toHaveTextContent("dark kept");
  });

  it("applies the choice when session storage refuses it, and says it is not kept", async () => {
    vi.spyOn(Storage.prototype, "setItem").mockImplementation(() => {
      throw new DOMException("denied", "SecurityError");
    });
    renderApp();
    await userEvent.click(screen.getByRole("button", { name: "Switch to dark mode" }));
    expect(document.documentElement).toHaveClass("dark");
    expect(screen.getByLabelText("theme")).toHaveTextContent("dark not kept");
  });

  it("follows the system when session storage cannot be read", () => {
    vi.spyOn(Storage.prototype, "getItem").mockImplementation(() => {
      throw new DOMException("denied", "SecurityError");
    });
    renderApp();
    expect(screen.getByLabelText("theme")).toHaveTextContent("system kept");
  });

  it("returns to the system mode", async () => {
    window.sessionStorage.setItem("ai-factory-theme", "dark");
    function FollowSystem() {
      const { setTheme } = useTheme();
      return <Button onClick={() => setTheme("system")}>Follow the system</Button>;
    }
    render(
      <ThemeProvider>
        <FollowSystem />
        <Probe />
      </ThemeProvider>,
    );
    await userEvent.click(screen.getByRole("button", { name: "Follow the system" }));
    expect(window.sessionStorage.getItem("ai-factory-theme")).toBeNull();
    expect(screen.getByLabelText("theme")).toHaveTextContent("system kept");
  });
});
