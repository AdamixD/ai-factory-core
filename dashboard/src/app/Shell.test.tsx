import { act, render, screen, waitFor, within } from "@testing-library/react";
import { beforeAll, describe, expect, it, vi } from "vitest";
import type { Dashboard } from "@/domain/dashboard";
import { fixture } from "@/test/fixture";
import { App } from "./App";

// Delivery is a lazy route (the chart library loads with it, spec 643): load it once before the tests, so a cold
// import under a loaded test run does not outlast the queries' wait.
beforeAll(() => import("@/features/delivery/DeliveryPage"), 30_000);

// The graph's canvas needs a browser; its tests (Graph.test.tsx) cover it.
vi.mock("@/features/graph/GraphCanvas", () => ({ GraphCanvas: () => null }));

// The shell of spec 579: "AI Factory" in the sidebar header with the mode under it, the
// repository line under every page header, and the document title (contracts/shell.md).

function show(path: string, dashboard: Dashboard = fixture()) {
  return render(<App initialPath={path} load={() => Promise.resolve(dashboard)} />);
}

/** A CI snapshot of `develop` (private, so no live read starts). */
const snapshot = (change?: (d: Dashboard) => void) =>
  fixture((d) => {
    d.generated.mode = "snapshot";
    d.generated.branch = "develop";
    d.repository.visibility = "private";
    change?.(d);
  });

const sidebarHeader = () => {
  const header = document.querySelector<HTMLElement>('[data-sidebar="header"]');
  if (!header) throw new Error("no sidebar header");
  return header;
};

const sidebar = () => {
  const element = document.querySelector<HTMLElement>('[data-slot="sidebar"]');
  if (!element) throw new Error("no sidebar");
  return element;
};

/** The repository line once the document has loaded. */
async function line(): Promise<HTMLElement> {
  await screen.findByRole("heading", { level: 1 });
  return waitFor(() => {
    const element = document.querySelector<HTMLElement>("p[data-repository-line]");
    if (!element) throw new Error("no repository line");
    return element;
  });
}

describe("sidebar header (spec 579 US1)", () => {
  it("names the tool and the local mode, never the repository", async () => {
    show("/");
    await waitFor(() => expect(within(sidebarHeader()).getByText("Local mode")).toBeInTheDocument());
    expect(within(sidebarHeader()).getByText("AI Factory")).toBeInTheDocument();
    expect(sidebar()).not.toHaveTextContent("acme/demo-core");
    expect(sidebar()).not.toHaveTextContent("demo-core");
  });

  it("names a CI snapshot", async () => {
    show("/", snapshot());
    await waitFor(() => expect(within(sidebarHeader()).getByText("CI snapshot")).toBeInTheDocument());
    expect(within(sidebarHeader()).getByText("AI Factory")).toBeInTheDocument();
  });

  it("keeps the product name in Polish and translates the mode", async () => {
    window.localStorage.setItem("locale", "pl");
    const { unmount } = show("/");
    await waitFor(() => expect(within(sidebarHeader()).getByText("Tryb lokalny")).toBeInTheDocument());
    expect(within(sidebarHeader()).getByText("AI Factory")).toBeInTheDocument();
    unmount();
    show("/", snapshot());
    await waitFor(() => expect(within(sidebarHeader()).getByText("Migawka z CI")).toBeInTheDocument());
  });

  it("shows no mode and holds the line's place before the document loads", async () => {
    render(<App initialPath="/" load={() => new Promise<Dashboard>(() => undefined)} />);
    expect(await screen.findByRole("heading", { level: 1, name: "Overview" })).toBeInTheDocument();
    expect(within(sidebarHeader()).getByText("AI Factory")).toBeInTheDocument();
    expect(within(sidebarHeader()).queryByText("Local mode")).toBeNull();
    expect(within(sidebarHeader()).queryByText("CI snapshot")).toBeNull();
    const placeholder = document.querySelector("[data-repository-line]");
    expect(placeholder).toHaveAttribute("data-slot", "skeleton");
    expect(placeholder).toHaveAttribute("aria-hidden", "true");
  });
});

describe("repository line (spec 579 US2)", () => {
  it("names the repository, the snapshot's branch and commit and when CI built it", async () => {
    show("/", snapshot());
    const shown = await line();
    expect(shown).toHaveTextContent(/^acme\/demo-core · develop @ 89de024 · Generated \S.*$/);
    const link = within(shown).getByRole("link", { name: "acme/demo-core" });
    expect(link).toHaveAttribute("href", "https://github.com/acme/demo-core");
    expect(link).toHaveAttribute("target", "_blank");
    expect(within(shown).getByText("develop").tagName).toBe("CODE");
    expect(within(shown).getByText("89de024").tagName).toBe("CODE");
  });

  it("says when the page last loaded the document locally", async () => {
    show("/");
    expect(await line()).toHaveTextContent(/^acme\/demo-core · feat\/4-edit-formulas @ 89de024 · Updated \S.*$/);
  });

  it("moves the time on with each local refresh", async () => {
    vi.useFakeTimers({ shouldAdvanceTime: true });
    try {
      let head = 0;
      const load = vi.fn(() => Promise.resolve(fixture((d) => (d.generated.head = `${++head}`.padStart(7, "0")))));
      render(<App initialPath="/" load={load} />);
      const shown = await line();
      expect(shown).toHaveTextContent(/ · Updated \S/);
      const first = shown.textContent;
      await act(async () => vi.advanceTimersByTime(5_000));
      await waitFor(() => expect(document.querySelector("p[data-repository-line]")?.textContent).not.toBe(first));
      expect(document.querySelector("p[data-repository-line]")).toHaveTextContent(/@ 0000002 · Updated \S/);
      const updated = (text: string | null | undefined) => text?.replace(/^.*·\s+Updated /, "");
      expect(updated(document.querySelector("p[data-repository-line]")?.textContent)).not.toBe(updated(first));
    } finally {
      vi.useRealTimers();
    }
  });

  it("shows the name as text without the repository's address", async () => {
    show("/", fixture((d) => (d.repository.url = null)));
    const shown = await line();
    expect(shown).toHaveTextContent(/^acme\/demo-core · /);
    expect(within(shown).queryByRole("link")).toBeNull();
  });

  it.each([
    ["no name", (d: Dashboard) => (d.repository.name = null), /^feat\/4-edit-formulas @ 89de024 · Updated /],
    ["no branch", (d: Dashboard) => (d.generated.branch = null), /^acme\/demo-core · 89de024 · Updated /],
    ["no commit", (d: Dashboard) => (d.generated.head = null), /^acme\/demo-core · feat\/4-edit-formulas · Updated /],
    [
      "neither branch nor commit",
      (d: Dashboard) => Object.assign(d.generated, { branch: null, head: null }),
      /^acme\/demo-core · Updated /,
    ],
  ])("leaves out what the document lacks: %s", async (_, change, expected) => {
    show("/", fixture(change));
    expect(await line()).toHaveTextContent(expected);
  });

  it("shows no line when the document cannot be read", async () => {
    render(<App initialPath="/" load={() => Promise.reject(new Error("HTTP 404"))} />);
    expect(await screen.findByText("The dashboard could not be loaded")).toBeInTheDocument();
    expect(document.querySelector("[data-repository-line]")).toBeNull();
  });

  it("keeps the line when a refresh fails", async () => {
    vi.useFakeTimers({ shouldAdvanceTime: true });
    try {
      const load = vi.fn<() => Promise<Dashboard>>().mockResolvedValueOnce(fixture()).mockRejectedValue(new Error("HTTP 500"));
      render(<App initialPath="/" load={load} />);
      await line();
      await act(async () => vi.advanceTimersByTime(5_000));
      expect(await screen.findByText("The latest refresh failed")).toBeInTheDocument();
      expect(await line()).toHaveTextContent(/^acme\/demo-core · /);
    } finally {
      vi.useRealTimers();
    }
  });

  it("is the only place that says when the state was generated or updated", async () => {
    show("/");
    const shown = await line();
    for (const text of screen.getAllByText(/^(Updated|Generated) /)) expect(shown).toContainElement(text);
  });

  it.each([
    ["Overview", "/"],
    ["Plan", "/plan"],
    ["Work in progress", "/work"],
    ["Delivery", "/delivery"],
    ["the execution card", "/delivery/execution?pr=10"],
    ["Graph", "/graph"],
    ["Requirements", "/requirements"],
    ["Decisions", "/decisions"],
    ["Changes", "/changes"],
    ["Findings", "/findings"],
    ["My branch", "/branch"],
  ])("is under the header of %s", async (_, path) => {
    show(path);
    const shown = await line();
    expect(within(shown).getByRole("link", { name: "acme/demo-core" })).toBeInTheDocument();
    expect(document.querySelectorAll("p[data-repository-line]")).toHaveLength(1);
  });

  it("is not on the page that is not found", async () => {
    show("/nowhere");
    expect(await screen.findByText("Page not found")).toBeInTheDocument();
    expect(document.querySelector("[data-repository-line]")).toBeNull();
  });
});

describe("document title (spec 579 US3)", () => {
  it("names the page and the tool before the document loads", async () => {
    render(<App initialPath="/plan" load={() => new Promise<Dashboard>(() => undefined)} />);
    expect(await screen.findByRole("heading", { level: 1, name: "Plan" })).toBeInTheDocument();
    await waitFor(() => expect(document.title).toBe("Plan · AI Factory"));
  });

  it.each([
    ["the repository without its owner", (d: Dashboard) => d, "Plan · AI Factory · demo-core"],
    ["a name without an owner", (d: Dashboard) => (d.repository.name = "demo"), "Plan · AI Factory · demo"],
    ["no name", (d: Dashboard) => (d.repository.name = null), "Plan · AI Factory"],
  ])("names the page, the tool and %s", async (_, change, title) => {
    show("/plan", fixture((d) => void change(d)));
    await line();
    await waitFor(() => expect(document.title).toBe(title));
  });
});
