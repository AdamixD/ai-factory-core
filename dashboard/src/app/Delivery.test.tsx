import { cleanup, render, screen, within } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { afterEach, describe, expect, it } from "vitest";
import type { Dashboard } from "@/domain/dashboard";
import { fixture } from "@/test/fixture";
import { jiraTracker } from "@/test/tracker";
import { ESCALATION_553, technicalRounds } from "@/test/rounds";
import { preloadDelivery } from "@/test/lazy";
import { App } from "./App";

preloadDelivery();

// Delivery and the execution card (FR-37, ADR-0097; spec 237) on the contract script's fixture.

function show(path: string, dashboard: Dashboard = fixture()) {
  return render(<App initialPath={path} load={() => Promise.resolve(dashboard)} />);
}

/** Render on the hash history, as the application runs, so a test can read the URL it writes. */
function showInUrl(path: string, dashboard: Dashboard = fixture()) {
  window.location.hash = `#${path}`;
  return render(<App load={() => Promise.resolve(dashboard)} />);
}

/** The search of the current URL, decoded. */
const url = () => new URLSearchParams(decodeURIComponent(window.location.hash).split("?")[1] ?? "");

// showInUrl writes the hash; a failing test must not leave it to the next one
afterEach(() => {
  window.location.hash = "";
});

/** A Delivery tile by its heading. */
function tile(name: string): HTMLElement {
  const card = screen.getByRole("heading", { level: 3, name }).closest("[data-slot='card']");
  expect(card).not.toBeNull();
  return card as HTMLElement;
}

// spec 643 US3: the change against the previous window of the same length (ADR-0115), sparklines and verdict badges
describe("Delivery trends", () => {
  it("says better by each measure's direction, with the change, a word and the previous value", async () => {
    show("/delivery?window=7d");
    await screen.findByRole("heading", { level: 3, name: "Merges" });
    // 2 merges, 2 before: no change and no colour
    const merges = tile("Merges");
    expect(within(merges).getByText("No change ·").closest("[data-change]")).toHaveAttribute("data-change", "same");
    expect(within(merges).getByText("before: 2")).toBeInTheDocument();
    expect(merges.querySelector("[data-change='same'] svg")).toBeNull();
    // a shorter lead time is better: a down arrow in the success colour
    const lead = tile("Lead time, median");
    const line = within(lead).getByText("−1 d 7 h, better ·").closest("[data-change]");
    expect(within(line as HTMLElement).getByText("before: 1 d 9 h")).toBeInTheDocument();
    expect(line).toHaveAttribute("data-change", "better");
    expect(line?.querySelector("svg")).toHaveClass("text-success", "lucide-arrow-down");
  });

  it("says worse in the destructive colour when a down-is-better measure grows", async () => {
    show(
      "/delivery?window=7d",
      fixture((d) => {
        const week = d.delivery.windows.find((window) => window.id === "7");
        if (week?.previous) week.previous.lead_time = { median: 3600, n: 1, reason: null };
      }),
    );
    await screen.findByRole("heading", { level: 3, name: "Merges" });
    const line = within(tile("Lead time, median")).getByText("+1 h, worse ·").closest("[data-change]");
    expect(within(line as HTMLElement).getByText("before: 1 h")).toBeInTheDocument();
    expect(line).toHaveAttribute("data-change", "worse");
    expect(line?.querySelector("svg")).toHaveClass("text-destructive", "lucide-arrow-up");
  });

  it("says better with an up arrow when an up-is-better measure grows", async () => {
    show(
      "/delivery?window=7d",
      fixture((d) => {
        const week = d.delivery.windows.find((window) => window.id === "7");
        if (week?.previous) week.previous.merges = 1;
      }),
    );
    await screen.findByRole("heading", { level: 3, name: "Merges" });
    const line = within(tile("Merges")).getByText("+1, better ·").closest("[data-change]");
    expect(line).toHaveAttribute("data-change", "better");
    expect(line?.querySelector("svg")).toHaveClass("text-success", "lucide-arrow-up");
    expect(within(line as HTMLElement).getByText("before: 1")).toBeInTheDocument();
  });

  it("names the current value as the missing one", async () => {
    show(
      "/delivery?window=7d",
      fixture((d) => {
        const week = d.delivery.windows.find((window) => window.id === "7");
        if (week) week.restore = { median: null, n: null, reason: "offline" };
      }),
    );
    await screen.findByRole("heading", { level: 3, name: "Merges" });
    expect(within(tile("Time to restore, median")).getByText("No comparison: unavailable")).toBeInTheDocument();
  });

  it("says why it cannot compare, never an arrow from 0", async () => {
    show("/delivery?window=90d");
    await screen.findByRole("heading", { level: 3, name: "Merges" });
    // the previous 90 days start before the history's first merge
    expect(within(tile("Merges")).getByText("No comparison: no earlier value")).toBeInTheDocument();
    expect(within(tile("Lead time, median")).getByText("No comparison: no earlier sample")).toBeInTheDocument();
    expect(tile("Merges").querySelector("[data-change] svg")).toBeNull();
  });

  it("compares no cost, no deferred findings and no release tag", async () => {
    show("/delivery");
    await screen.findByText("Released 55 d 22 h ago");
    for (const name of ["Total cost", "Cost per pull request, median", "Open deferred findings", "Releases"]) {
      expect(within(tile(name)).queryByText(/before:|No comparison|No earlier window/)).toBeNull();
    }
    // the previous window of the release window starts before the history: no count to compare with
    expect(within(tile("Merges")).getByText("No comparison: no earlier value")).toBeInTheDocument();
  });

  it("draws the merges and lead time sparklines hidden from screen readers", async () => {
    show("/delivery");
    await screen.findByText("Released 55 d 22 h ago");
    const sparklines = document.querySelectorAll("[data-slot='sparkline']");
    expect(sparklines.length).toBeGreaterThan(0);
    for (const sparkline of sparklines) expect(sparkline).toHaveAttribute("aria-hidden", "true");
    expect(tile("Merges").querySelector("[data-slot='sparkline']")).not.toBeNull();
    expect(tile("Releases").querySelector("[data-slot='sparkline']")).toBeNull();
  });

  it("shows each merged pull request's verdict as a status badge with its round", async () => {
    show("/delivery?window=90d");
    const table = await screen.findByRole("table", { name: "Merged pull requests" });
    const badges = [...table.querySelectorAll("[data-tone]")];
    expect(badges.length).toBeGreaterThan(0);
    for (const badge of badges) expect(["pass", "pass with remarks", "blocked"]).toContain(badge.textContent);
    expect(within(table).getAllByText(/^round \d+$/).length).toBe(badges.length);
  });
});

describe("Delivery", () => {
  it("shows the window's aggregates, each with its sample size", async () => {
    show("/delivery");
    expect(await screen.findByRole("heading", { level: 1, name: "Delivery" })).toBeInTheDocument();
    expect(await screen.findByText("Released 55 d 22 h ago")).toBeInTheDocument();
    expect(screen.getByText("10 h 30 min")).toBeInTheDocument();
    expect(screen.getByText("n = 4")).toBeInTheDocument();
    expect(screen.getByText("200%")).toBeInTheDocument();
    expect(screen.getByText("2 Bugs per 1 feature")).toBeInTheDocument();
    expect(screen.getByText("An approximation: Bugs opened per merged feature.")).toBeInTheDocument();
    expect(screen.getByText("1 d 2 h")).toBeInTheDocument();
    expect(screen.getByText("1 of 3 pull requests")).toBeInTheDocument();
    expect(screen.getByText("33%")).toBeInTheDocument();
    expect(screen.getByText("0 P0 · 1 P1")).toBeInTheDocument();
    const table = screen.getByRole("table", { name: "Merged pull requests" });
    expect(within(table).getAllByRole("row")).toHaveLength(5);
    expect(within(table).getByRole("link", { name: "Execution card of #10" })).toBeInTheDocument();
  });

  it("switches the window", async () => {
    show("/delivery");
    await screen.findByText("Released 55 d 22 h ago");
    await userEvent.click(screen.getByRole("button", { name: "90 days" }));
    expect(await screen.findByText("0.1 per week")).toBeInTheDocument(); // releases: 1 in 90 days
    expect(within(screen.getByRole("table", { name: "Merged pull requests" })).getAllByRole("row")).toHaveLength(6);
  });

  it("offers the windows of 1 and 7 days in order and keeps the choice in the URL (spec 577)", async () => {
    showInUrl("/delivery");
    await screen.findByText("Released 55 d 22 h ago");
    const group = screen.getByRole("group", { name: "Window" });
    expect(within(group).getAllByRole("button").map((button) => button.textContent)).toEqual([
      "Since the latest release",
      "1 day",
      "7 days",
      "30 days",
      "90 days",
    ]);
    await userEvent.click(within(group).getByRole("button", { name: "7 days" }));
    expect(url().get("window")).toBe("7d");
    // 2 merges in 7 days: the count, no rate per week (CR-030)
    const merges = (await screen.findByRole("heading", { level: 3, name: "Merges" })).closest("[data-slot='card']");
    expect(merges).not.toBeNull();
    expect(within(merges as HTMLElement).getByText("2")).toBeInTheDocument();
    expect(screen.queryByText(/per week/)).not.toBeInTheDocument();
    expect(screen.getByText("n = 2")).toBeInTheDocument();
  });

  it("restores the window from the URL and falls back to the latest release", async () => {
    show("/delivery?window=1d");
    const group = await screen.findByRole("group", { name: "Window" });
    expect(within(group).getByRole("button", { name: "1 day" })).toHaveAttribute("aria-pressed", "true");
    expect(await screen.findAllByText("No sample")).not.toHaveLength(0);
    cleanup();
    show("/delivery?window=bogus");
    const fallback = await screen.findByRole("group", { name: "Window" });
    expect(within(fallback).getByRole("button", { name: "Since the latest release" })).toHaveAttribute("aria-pressed", "true");
  });

  it("chooses the window from the select that replaces the buttons below 640 px", async () => {
    showInUrl("/delivery");
    await screen.findByText("Released 55 d 22 h ago");
    await userEvent.click(screen.getByRole("combobox", { name: "Window" }));
    await userEvent.click(await screen.findByRole("option", { name: "1 day" }));
    expect(url().get("window")).toBe("1d");
  });

  it("returns the merged pull requests to their first page when a window is chosen, in either form", async () => {
    // 12 more merges than the fixture's, so the table of 10 rows has a second page in every window
    const many = fixture((d) => {
      const merged = d.delivery.pull_requests.find((fact) => fact.number === 13);
      if (!merged) return;
      for (let i = 0; i < 12; i++) d.delivery.pull_requests.push({ ...structuredClone(merged), number: 100 + i });
    });
    showInUrl("/delivery?page=2&size=10", many);
    await screen.findByText("Released 55 d 22 h ago");
    expect(url().get("page")).toBe("2");
    await userEvent.click(screen.getByRole("combobox", { name: "Window" }));
    await userEvent.click(await screen.findByRole("option", { name: "90 days" }));
    expect(url().get("window")).toBe("90d");
    expect(url().get("page") ?? "1").toBe("1");
    cleanup();
    showInUrl("/delivery?window=90d&page=2&size=10", many);
    const group = await screen.findByRole("group", { name: "Window" });
    expect(url().get("page")).toBe("2");
    await userEvent.click(within(group).getByRole("button", { name: "30 days" }));
    expect(url().get("window")).toBe("30d");
    expect(url().get("page") ?? "1").toBe("1");
  });

  it("shows no rate per week for a release window of at most 7 days", async () => {
    show(
      "/delivery",
      fixture((d) => {
        const release = d.delivery.windows.find((period) => period.id === "release");
        if (release) release.seconds = 3 * 86400;
      }),
    );
    await screen.findByText("Released 3 d ago");
    expect(screen.queryByText(/per week/)).not.toBeInTheDocument();
  });

  it("says why a measure is missing and never shows 0 for it", async () => {
    show(
      "/delivery",
      fixture((d) => {
        d.delivery.sources.issues = { available: false, reason: "offline", typed: false };
        const [release] = d.delivery.windows;
        if (!release) return;
        release.lead_time = { median: null, n: 0, reason: null };
        release.restore = { median: null, n: null, reason: "offline" };
        release.change_failure = { bugs: null, features: 1, reason: "offline" };
      }),
    );
    expect(await screen.findByText("Some GitHub data is unavailable")).toBeInTheDocument();
    expect(screen.getByText("Issues and Bugs: offline.")).toBeInTheDocument();
    expect(screen.getByText("No sample")).toBeInTheDocument();
    expect(screen.getByText("n = 0")).toBeInTheDocument();
    expect(screen.getAllByText("Unavailable")).toHaveLength(2);
  });

  it("shows the window's agent cost with n and the pull requests without a cost", async () => {
    show("/delivery");
    const section = await screen.findByRole("region", { name: "Agent cost" });
    expect(within(section).getByText("An estimate at list prices as of Dec 1, 2026. A subscription plan does not pay per token.")).toBeInTheDocument();
    expect(within(section).getAllByText("$23.28–$23.45")).toHaveLength(2); // total and median of one pull request
    expect(within(section).getAllByText("n = 1 · 3 merged pull requests without a cost")).toHaveLength(2);
    const table = screen.getByRole("table", { name: "Merged pull requests" });
    expect(within(table).getByRole("columnheader", { name: "Cost" })).toBeInTheDocument();
    expect(within(table).getByText("$23.28–$23.45")).toBeInTheDocument();
    expect(within(table).getAllByText("no data").length).toBeGreaterThan(0); // no record and no line
    expect(within(table).getAllByText("unknown").length).toBeGreaterThan(0); // a Usage: line has no per-model tokens: the card says why
  });

  it("sorts the merged pull requests by their cost, unknown last either way", async () => {
    show(
      "/delivery?window=90d",
      fixture((d) => {
        const set = (number: number, low: number | null, high: number | null) => {
          const fact = d.delivery.pull_requests.find((candidate) => candidate.number === number);
          if (fact) fact.usage.cost = { low, high, as_of: low === null ? null : "2026-12-01", reason: low === null ? "no price for model gpt-5" : null };
        };
        set(10, 23.275, 23.4455); // a range sorts by its low end
        set(11, 5, 5);
        set(14, null, null);
      }),
    );
    const table = await screen.findByRole("table", { name: "Merged pull requests" });
    const order = () =>
      within(table)
        .getAllByRole("row")
        .slice(1)
        .map((row) => within(row).getAllByRole("cell")[0]?.textContent);
    const sort = within(table).getByRole("button", { name: /Cost/ });
    await userEvent.click(sort);
    expect(order().slice(0, 2)).toEqual(["#11", "#10"]); // ascending: $5, then the range from $23.28
    await userEvent.click(sort);
    expect(order().slice(0, 2)).toEqual(["#10", "#11"]); // descending: the unknown costs stay below the known ones
    expect(order().slice(2)).not.toContain("#11");
  });

  it("says No sample for a window without a cost, never $0", async () => {
    show(
      "/delivery",
      fixture((d) => {
        for (const period of d.delivery.windows) period.cost = { total: null, median: null, n: 0, without: 2, reason: null };
      }),
    );
    const section = await screen.findByRole("region", { name: "Agent cost" });
    expect(within(section).getAllByText("No sample")).toHaveLength(2);
    expect(within(section).queryByText(/\$0/)).toBeNull();
  });

  it("says Unavailable without a price table, never $0", async () => {
    show(
      "/delivery",
      fixture((d) => {
        for (const period of d.delivery.windows) period.cost = { total: null, median: null, n: 0, without: 2, reason: null };
        d.delivery.prices = { available: false, reason: "no price table", as_of: null };
      }),
    );
    const section = await screen.findByRole("region", { name: "Agent cost" });
    expect(within(section).getAllByText("Unavailable")).toHaveLength(2); // the source is missing, not the sample
    expect(within(section).getAllByText("n = 0 · 2 merged pull requests without a cost")).toHaveLength(2);
    expect(within(section).getAllByText("No cost: no price table.")).toHaveLength(2);
    expect(within(section).queryByText(/\$0/)).toBeNull();
  });

  it("says when there is no release yet", async () => {
    show(
      "/delivery",
      fixture((d) => {
        const [release] = d.delivery.windows;
        if (release)
          Object.assign(release, {
            start: null,
            release: null,
            seconds: null,
            merges: null,
            releases: null,
            lead_time: { median: null, n: null, reason: "no release tag" },
            restore: { median: null, n: null, reason: "no release tag" },
            change_failure: { bugs: null, features: null, reason: "no release tag" },
            review: { first_pass: null, rounds: null, findings: null },
            cost: { total: null, median: null, n: null, without: null, reason: "no release tag" },
          });
      }),
    );
    expect(await screen.findByText(/There is no release tag yet/)).toBeInTheDocument();
    expect(screen.queryByRole("heading", { name: "Flow" })).toBeNull();
    expect(screen.queryByText("no release tag")).toBeNull();
  });
});

describe("Execution card", () => {
  it("shows a full-path pull request with its record", async () => {
    show("/delivery/execution?pr=10");
    const card = await screen.findByRole("region", { name: /Pull request #10/ });
    expect(within(card).getByText("Issue → first commit")).toBeInTheDocument();
    expect(within(card).getByText("13 d")).toBeInTheDocument(); // 20 Dec 09:00 → 2 Jan 09:00
    expect(within(card).getByText("7 files, +38 −1")).toBeInTheDocument();
    expect(within(card).getByText("1 of 2 tasks done")).toBeInTheDocument();
    expect(within(card).getByRole("table", { name: "Review" })).toHaveTextContent("blocked");
    const steps = within(card).getByRole("table", { name: "Spec Kit steps" });
    expect(within(steps).getAllByText("session (claude-code)")).toHaveLength(2);
    expect(within(steps).getAllByText("from commits, approximate")).toHaveLength(3);
    expect(within(steps).getByText("Review")).toBeInTheDocument(); // the seventh step of a version 2 record (spec 525)
    expect(within(steps).getByText("review record, approximate")).toBeInTheDocument();
    expect(within(card).getByText("aaaaaaa")).toBeInTheDocument();
    const usage = within(card).getByRole("table", { name: "Agent usage" });
    expect(within(usage).getByText("unavailable")).toBeInTheDocument();
    const tokens = within(card).getByRole("table", { name: "Tokens and cost" });
    for (const header of ["Cost", "Input", "Cache read", "Cache write", "Output", "Tokens"]) {
      expect(within(tokens).getByRole("columnheader", { name: header })).toBeInTheDocument();
    }
    expect(within(tokens).getByRole("columnheader", { name: "Cost" })).toHaveClass("text-right"); // an amount aligns to the end
    expect(within(tokens).getByText("42,100,000")).toBeInTheDocument(); // cache read
    expect(within(tokens).getByText("43,737,000")).toBeInTheDocument(); // all tokens
    expect(within(tokens).getByText("$23.28–$23.45")).toBeInTheDocument(); // Haiku 5.5 subagents: no split, a long-prompt tier
    expect(within(tokens).getByText("unknown – not measured")).toBeInTheDocument(); // Copilot: every unknown cost says why
    expect(within(card).getByText("Total cost: $23.28–$23.45")).toBeInTheDocument();
    expect(within(card).getByText("An estimate at list prices as of Dec 1, 2026. A subscription plan does not pay per token.")).toBeInTheDocument();
  });

  it("shows an exact cost, a cost below a cent and an unknown cost with its reason", async () => {
    const cost = (low: number | null, high: number | null, reason: string | null = null) => ({ low, high, as_of: low === null ? null : "2026-12-10", reason });
    const view = (total: ReturnType<typeof cost>) =>
      show(
        "/delivery/execution?pr=10",
        fixture((d) => {
          const fact = d.delivery.pull_requests.find((candidate) => candidate.number === 10);
          const [tool] = fact?.usage.tools ?? [];
          if (fact && tool) fact.usage.cost = tool.cost = total;
        }),
      );
    view(cost(31.5, 31.5));
    expect(await screen.findByText("Total cost: $31.50")).toBeInTheDocument();
    cleanup();
    view(cost(0.004, 0.004));
    expect(await screen.findByText("Total cost: < $0.01")).toBeInTheDocument();
    cleanup();
    view(cost(null, null, "no price for model gpt-5"));
    expect(await screen.findByText("Total cost unknown – no price for model gpt-5.")).toBeInTheDocument();
    expect(within(screen.getByRole("table", { name: "Tokens and cost" })).getByText("unknown – no price for model gpt-5")).toBeInTheDocument();
    expect(screen.queryByText(/An estimate at list prices/)).toBeNull(); // no cost is known, so nothing is estimated
  });

  it("labels a known tool cost as an estimate when the total is unknown", async () => {
    show(
      "/delivery/execution?pr=10",
      fixture((d) => {
        const fact = d.delivery.pull_requests.find((candidate) => candidate.number === 10);
        const copilot = fact?.usage.tools[1];
        if (!fact || !copilot) return;
        Object.assign(copilot, { status: "measured", models: ["gpt-5"] });
        copilot.cost = { low: null, high: null, as_of: null, reason: "no price for model gpt-5" };
        fact.usage.cost = { low: null, high: null, as_of: null, reason: "copilot: no price for model gpt-5" };
      }),
    );
    const card = await screen.findByRole("region", { name: /Pull request #10/ });
    expect(within(card).getByText("Total cost unknown – copilot: no price for model gpt-5.")).toBeInTheDocument();
    expect(within(card).getByText("$23.28–$23.45")).toBeInTheDocument();
    expect(within(card).getByText("An estimate at list prices as of Dec 1, 2026. A subscription plan does not pay per token.")).toBeInTheDocument();
  });

  it("shows the six steps of a version 1 record and a start from the feature hook", async () => {
    show(
      "/delivery/execution?pr=10",
      fixture((d) => {
        const fact = d.delivery.pull_requests.find((candidate) => candidate.number === 10);
        if (!fact?.usage.steps) return;
        fact.usage.steps = fact.usage.steps.filter((step) => step.step !== "review"); // a version 1 record (spec 525 AC US3/5)
        const [specify] = fact.usage.steps;
        if (specify) specify.source = "hook";
      }),
    );
    const card = await screen.findByRole("region", { name: /Pull request #10/ });
    const steps = within(card).getByRole("table", { name: "Spec Kit steps" });
    expect(within(steps).getAllByRole("row")).toHaveLength(7); // the header and six steps
    expect(within(steps).queryByText("Review")).toBeNull();
    expect(within(steps).getByText("feature hook, approximate")).toBeInTheDocument();
  });

  it("formats the cost and short durations for the Polish locale", async () => {
    window.localStorage.setItem("locale", "pl");
    try {
      show("/delivery/execution?pr=10");
      const card = await screen.findByRole("region", { name: /Pull request #10/ });
      expect(within(card).getByText("Koszt łączny: 23,28 USD–23,45 USD")).toBeInTheDocument();
      expect(within(card).getAllByText("z commitów, w przybliżeniu")).toHaveLength(3);
      expect(within(card).getByText("zapis przeglądu, w przybliżeniu")).toBeInTheDocument();
    } finally {
      window.localStorage.removeItem("locale");
    }
  });

  it("labels each round as a review round or a technical round, with the counts (spec 565 US1)", async () => {
    show("/delivery/execution?pr=10", fixture(technicalRounds));
    const card = await screen.findByRole("region", { name: /Pull request #10/ });
    expect(within(card).getByText("4 review rounds, 1 technical round")).toBeInTheDocument();
    const table = within(card).getByRole("table", { name: "Review" });
    const rows = within(table).getAllByRole("row").slice(1);
    expect(rows.map((row) => within(row).getAllByRole("cell")[1]?.textContent)).toEqual([
      "Review round 1",
      "Review round 2",
      "Review round 3",
      // the reason's code spans are shown as code, as elsewhere on the card (Inline)
      "Technical – CICI Roadmap fails because, with US-17 done, every item citing FR-34 has ended (ADR-0076), so FR-34 was set implemented",
      "Review round 4",
    ]);
    expect(within(rows[3] as HTMLElement).getByText("Roadmap").tagName).toBe("CODE");
    expect(within(rows[3] as HTMLElement).getAllByRole("cell")[0]).toHaveTextContent("4"); // the heading stays
    expect(within(rows[4] as HTMLElement).getAllByRole("cell")[0]).toHaveTextContent("5");
  });

  it("shows the scope, the escalation verbatim and the commit linked (spec 565 US2)", async () => {
    show("/delivery/execution?pr=10", fixture(technicalRounds));
    const card = await screen.findByRole("region", { name: /Pull request #10/ });
    const table = within(card).getByRole("table", { name: "Review" });
    for (const header of ["Round", "Kind", "Date", "Verdict", "Scope", "Escalation", "Commit", "P0", "P3"]) {
      expect(within(table).getByRole("columnheader", { name: header })).toBeInTheDocument();
    }
    const last = within(table).getAllByRole("row")[5] as HTMLElement;
    expect(within(last).getByText("narrow")).toBeInTheDocument();
    expect(within(last).getByText(ESCALATION_553)).toBeInTheDocument();
    expect(within(last).getByRole("link", { name: "c7dc23b" })).toHaveAttribute("href", "https://github.com/acme/demo-core/commit/c7dc23bd");
    const first = within(table).getAllByRole("row")[1] as HTMLElement;
    expect(within(first).getAllByText("–")).toHaveLength(2); // no scope, no escalation: nothing inferred
  });

  it("keeps the escalation's words untranslated in Polish and links no commit without a repository URL", async () => {
    window.localStorage.setItem("locale", "pl");
    try {
      show(
        "/delivery/execution?pr=10",
        fixture((d) => {
          technicalRounds(d);
          d.repository.url = null;
          const technical = d.delivery.pull_requests.find((candidate) => candidate.number === 10)?.review.rounds[3];
          if (technical) Object.assign(technical, { kind: "base merge", reason: "develop moved", scope: "wide", escalated: "Yes, once more." });
        }),
      );
      const card = await screen.findByRole("region", { name: /Pull request #10/ });
      expect(within(card).getByText("4 rundy przeglądu, 1 runda techniczna")).toBeInTheDocument();
      const table = within(card).getByRole("table", { name: "Przegląd" });
      expect(within(table).getByText("Techniczna – scalenie bazy")).toBeInTheDocument();
      expect(within(table).getByText("Runda przeglądu 4")).toBeInTheDocument();
      expect(within(table).getByText("wide")).toBeInTheDocument(); // a scope other than narrow stays verbatim
      expect(within(table).getAllByText("wąski")).toHaveLength(1);
      expect(within(table).getByText("Yes, once more.")).toBeInTheDocument();
      expect(within(table).getByText(ESCALATION_553)).toBeInTheDocument();
      expect(within(table).queryAllByRole("link")).toHaveLength(0);
      expect(within(table).getByText("c7dc23b")).toBeInTheDocument();
    } finally {
      window.localStorage.removeItem("locale");
    }
  });

  it("labels a Kind: line the gate rejects as Technical and leaves it out of the review count (spec 565 AC US1/3)", async () => {
    const rejected = (d: Dashboard) => {
      technicalRounds(d);
      const round = d.delivery.pull_requests.find((candidate) => candidate.number === 10)?.review.rounds[3];
      if (round) Object.assign(round, { kind: "technical", reason: null });
    };
    show("/delivery/execution?pr=10", fixture(rejected));
    const card = await screen.findByRole("region", { name: /Pull request #10/ });
    expect(within(card).getByText("4 review rounds, 1 technical round")).toBeInTheDocument();
    const row = within(within(card).getByRole("table", { name: "Review" })).getAllByRole("row")[4] as HTMLElement;
    expect(within(row).getAllByRole("cell")[1]).toHaveTextContent(/^Technical$/);
    cleanup();
    window.localStorage.setItem("locale", "pl");
    try {
      show("/delivery/execution?pr=10", fixture(rejected));
      const polish = await screen.findByRole("region", { name: /Pull request #10/ });
      expect(within(polish).getByText("Techniczna")).toBeInTheDocument();
    } finally {
      window.localStorage.removeItem("locale");
    }
  });

  it("reads rounds without the spec 565 fields as review rounds by their heading (spec 565 US3)", async () => {
    show(
      "/delivery/execution?pr=10",
      fixture((d) => {
        const fact = d.delivery.pull_requests.find((candidate) => candidate.number === 10);
        // a document written before spec 565: the five fields are missing
        if (fact) fact.review.rounds = fact.review.rounds.map(({ number, sha, date, verdict, axes, findings }) => ({ number, sha, date, verdict, axes, findings }));
      }),
    );
    const card = await screen.findByRole("region", { name: /Pull request #10/ });
    expect(within(card).getByText("2 review rounds, 0 technical rounds")).toBeInTheDocument();
    const table = within(card).getByRole("table", { name: "Review" });
    expect(within(table).getByText("Review round 1")).toBeInTheDocument();
    expect(within(table).getByText("Review round 2")).toBeInTheDocument();
    expect(within(table).getAllByText("–")).toHaveLength(4); // scope and escalation of both rounds
  });

  it("shows the lean line and no data", async () => {
    show("/delivery/execution?pr=11");
    const card = await screen.findByRole("region", { name: /Pull request #11/ });
    expect(within(card).getByText("Round 2 – from the lean path's review line.", { exact: false })).toBeInTheDocument();
    expect(within(card).getByText("pass").closest("[data-tone]")).toHaveAttribute("data-tone", "success");
    expect(within(card).getByText("No step timeline: the usage comes from the description's line.")).toBeInTheDocument();
    expect(within(card).getByText("1,000")).toBeInTheDocument();
  });

  it("says no data for an invalid record, with the reason once", async () => {
    show(
      "/delivery/execution?pr=10",
      fixture((d) => {
        const fact = d.delivery.pull_requests.find((candidate) => candidate.number === 10);
        const reason = "the record is invalid: head is not a full SHA";
        if (fact) fact.usage = { source: null, reason, head: null, measured_at: null, tools: [], steps: null, cost: { low: null, high: null, as_of: null, reason } };
      }),
    );
    const card = await screen.findByRole("region", { name: /Pull request #10/ });
    expect(within(card).getByText("No data; the reason is under Agent usage.")).toBeInTheDocument();
    expect(within(card).getByText("No data: the record is invalid: head is not a full SHA.")).toBeInTheDocument();
  });

  it("says no data with the reason", async () => {
    show("/delivery/execution?pr=13");
    const card = await screen.findByRole("region", { name: /Pull request #13/ });
    expect(within(card).getByText("No data: no execution record and no Usage: line.")).toBeInTheDocument();
    expect(within(card).getByText("No data; the reason is under Agent usage.")).toBeInTheDocument();
    expect(within(card).getByText("No review record.")).toBeInTheDocument();
  });

  it("shows an open pull request's CI state and review comment, and no merge", async () => {
    show("/delivery/execution?pr=30");
    const card = await screen.findByRole("region", { name: /Pull request #30/ });
    expect(within(card).getByText("open")).toBeInTheDocument();
    expect(within(card).getByText("CI on the latest commit")).toBeInTheDocument();
    expect(within(card).getByText("Failing")).toBeInTheDocument();
    expect(within(card).getByText("Round 2 – from the review comment.", { exact: false })).toBeInTheDocument();
    expect(within(card).getByText("pass with remarks").closest("[data-tone]")).toHaveAttribute("data-tone", "success");
    expect(within(card).getByText("Failed CI runs so far")).toBeInTheDocument();
    expect(within(card).getAllByText("not merged yet")).toHaveLength(2);
    expect(within(card).getByText("2,400,000")).toBeInTheDocument();
    expect(screen.getByRole("link", { name: "Open Delivery" })).toHaveAttribute("href", "/delivery");
  });

  it("shows every pull request of an item", async () => {
    show("/delivery/execution?item=US-04");
    expect(await screen.findByRole("heading", { level: 2, name: "US-04 Edit formulas (ADR-0001)" })).toBeInTheDocument();
    expect(screen.getAllByRole("region", { name: /Pull request #/ }).map((card) => card.getAttribute("aria-labelledby"))).toEqual(["card-10", "card-30", "card-33"]);
    expect(screen.getAllByText("not merged yet").length).toBeGreaterThan(0);
  });

  it("says what is missing", async () => {
    const view = show("/delivery/execution?pr=99");
    expect(await screen.findByText("No pull request #99 in the dashboard")).toBeInTheDocument();
    view.unmount();
    show("/delivery/execution?item=US-99");
    expect(await screen.findByText("No item US-99 in the roadmap")).toBeInTheDocument();
  });

  it("opens from Work in progress, the plan and Delivery", async () => {
    const view = show("/work");
    expect(await screen.findByRole("link", { name: "Execution card of #30" })).toHaveAttribute("href", "/delivery/execution?pr=30");
    view.unmount();
    show("/plan");
    expect(await screen.findByRole("link", { name: "Execution card of US-04" })).toHaveAttribute("href", "/delivery/execution?item=US-04");
  });
});

describe("item and epic of each merged pull request (spec 620)", () => {
  const numbers = (table: HTMLElement) =>
    within(table)
      .getAllByRole("row")
      .slice(1)
      .map((row) => within(row).getAllByRole("link")[0]?.textContent);

  it("shows them in the merged table and filters by them in the URL", async () => {
    const view = show("/delivery");
    const table = await screen.findByRole("table", { name: "Merged pull requests" });
    const fix = within(table).getByRole("link", { name: "Execution card of #14" }).closest("tr") as HTMLElement;
    // the Bug #24 has no roadmap row; its epic #40 neither
    expect(within(fix).getByRole("link", { name: "#24: Rounding error" })).toHaveAttribute("href", "https://github.com/acme/demo-core/issues/24");
    expect(within(fix).getByRole("link", { name: "#40: Maintenance" })).toBeInTheDocument();
    view.unmount();
    show("/delivery?epic=E3&q=%2310");
    const filtered = await screen.findByRole("table", { name: "Merged pull requests" });
    // the filter and the search narrow the table only: the window's measures stay
    expect(screen.getByText("n = 4")).toBeInTheDocument();
    expect(screen.getByText("2 Bugs per 1 feature")).toBeInTheDocument();
    expect(numbers(filtered)).toEqual(["#10"]);
    cleanup();
    show(`/delivery?q=${encodeURIComponent("#40")}&window=90d`);
    // the search also finds a merged pull request by its epic's label
    expect(numbers(await screen.findByRole("table", { name: "Merged pull requests" }))).toEqual(["#14"]);
    cleanup();
    show("/delivery?epic=E3");
    const epic = await screen.findByRole("table", { name: "Merged pull requests" });
    expect(numbers(epic)).not.toContain("#14");
    expect(numbers(epic).length).toBeGreaterThan(0);
    cleanup();
    show(`/delivery?item=${encodeURIComponent('["#24"]')}&window=90d`);
    expect(numbers(await screen.findByRole("table", { name: "Merged pull requests" }))).toEqual(["#14"]);
  });

  it("shows the item and the epic on the execution card", async () => {
    show("/delivery/execution?pr=14");
    const card = await screen.findByRole("region", { name: /Pull request #14/ });
    expect(within(card).getByRole("link", { name: "Item #24: Rounding error" })).toBeInTheDocument();
    expect(within(card).getByRole("link", { name: "Epic #40: Maintenance" })).toHaveAttribute("href", "https://github.com/acme/demo-core/issues/40");
  });
});

describe("the Jira key after the item and the epic (spec 621)", () => {
  const withJira = (reason?: string) => fixture((d) => (d.tracker = jiraTracker(reason)));

  it("links each registered item and epic of a merged pull request to its ticket", async () => {
    show("/delivery", withJira());
    const table = await screen.findByRole("table", { name: "Merged pull requests" });
    const fix = within(table).getByRole("link", { name: "Execution card of #14" }).closest("tr") as HTMLElement;
    expect(within(fix).getByRole("link", { name: "Jira ticket FIN-7" })).toHaveAttribute("href", "https://example.atlassian.net/browse/FIN-7");
    expect(within(fix).getByRole("link", { name: "Jira ticket FIN-8" })).toHaveAttribute("href", "https://example.atlassian.net/browse/FIN-8");
    expect(screen.queryByText(/^Jira keys:/)).toBeNull();
  });

  it("shows the keys in the execution card's badges", async () => {
    show("/delivery/execution?pr=14", withJira());
    const card = await screen.findByRole("region", { name: /Pull request #14/ });
    expect(within(card).getByRole("link", { name: "Jira ticket FIN-7" })).toBeInTheDocument();
    expect(within(card).getByRole("link", { name: "Jira ticket FIN-8" })).toBeInTheDocument();
  });

  it("says once why the keys are missing and keeps every row", async () => {
    show("/delivery", withJira("no report (the artifact has expired)"));
    const table = await screen.findByRole("table", { name: "Merged pull requests" });
    expect(screen.getByText("Jira keys: no report (the artifact has expired)")).toBeInTheDocument();
    expect(within(table).queryByRole("link", { name: /^Jira ticket / })).toBeNull();
    expect(within(table).getByRole("link", { name: "Execution card of #14" })).toBeInTheDocument();
  });

  it("shows no key and no notice without a tracker", async () => {
    show("/delivery");
    await screen.findByRole("table", { name: "Merged pull requests" });
    expect(screen.queryByRole("link", { name: /^Jira ticket / })).toBeNull();
    expect(screen.queryByText(/^Jira keys:/)).toBeNull();
  });
});

describe("a merged pull request whose branch names no issue (spec 620, AC US1/5)", () => {
  const withoutIssue = () => fixture((d) => Object.assign(d.delivery.pull_requests.find((fact) => fact.number === 13)!, { issue: null, item: null }));

  it("shows – in the merged table", async () => {
    show("/delivery", withoutIssue());
    const table = await screen.findByRole("table", { name: "Merged pull requests" });
    const row = within(table).getByRole("link", { name: "Execution card of #13" }).closest("tr") as HTMLElement;
    expect(within(row).getAllByText("–")).toHaveLength(2);
    expect(within(row).getAllByRole("link")).toHaveLength(1); // the card only, no issue
  });

  it("shows no item or epic badge on the execution card", async () => {
    show("/delivery/execution?pr=13", withoutIssue());
    const card = await screen.findByRole("region", { name: /Pull request #13/ });
    expect(within(card).queryByRole("link", { name: /^(Item|Epic) / })).toBeNull();
  });
});
