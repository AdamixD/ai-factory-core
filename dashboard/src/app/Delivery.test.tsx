import { cleanup, render, screen, within } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { describe, expect, it } from "vitest";
import type { Dashboard } from "@/domain/dashboard";
import { fixture } from "@/test/fixture";
import { App } from "./App";

// Delivery and the execution card (FR-37, ADR-0097; spec 237) on the contract script's fixture.

function show(path: string, dashboard: Dashboard = fixture()) {
  return render(<App initialPath={path} load={() => Promise.resolve(dashboard)} />);
}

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
    expect(within(section).getByText("An estimate at list prices as of Dec 10, 2026. A subscription plan does not pay per token.")).toBeInTheDocument();
    expect(within(section).getAllByText("$23.28–$23.45")).toHaveLength(2); // total and median of one pull request
    expect(within(section).getAllByText("n = 1 · 3 merged pull requests without a cost")).toHaveLength(2);
    const table = screen.getByRole("table", { name: "Merged pull requests" });
    expect(within(table).getByRole("columnheader", { name: "Cost" })).toBeInTheDocument();
    expect(within(table).getByText("$23.28–$23.45")).toBeInTheDocument();
    expect(within(table).getAllByText("no data").length).toBeGreaterThan(0); // no record and no line
    expect(within(table).getAllByText("unknown").length).toBeGreaterThan(0); // a Usage: line has no per-model tokens
  });

  it("says No sample for a window without a cost, never $0", async () => {
    show(
      "/delivery",
      fixture((d) => {
        for (const period of d.delivery.windows) period.cost = { total: null, median: null, n: 0, without: 2, reason: null };
        d.delivery.prices = { available: false, reason: "no price table", as_of: null };
      }),
    );
    const section = await screen.findByRole("region", { name: "Agent cost" });
    expect(within(section).getAllByText("No sample")).toHaveLength(2);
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
    expect(within(steps).getAllByText("commits (end of step, approximate)")).toHaveLength(3);
    expect(within(card).getByText("aaaaaaa")).toBeInTheDocument();
    const usage = within(card).getByRole("table", { name: "Agent usage" });
    for (const header of ["Input", "Cache read", "Cache write", "Output", "Tokens", "Cost"]) {
      expect(within(usage).getByRole("columnheader", { name: header })).toBeInTheDocument();
    }
    expect(within(usage).getByText("42,100,000")).toBeInTheDocument(); // cache read
    expect(within(usage).getByText("43,737,000")).toBeInTheDocument(); // all tokens
    expect(within(usage).getByText("$23.28–$23.45")).toBeInTheDocument(); // Haiku 5.5 subagents: no split, a long-prompt tier
    expect(within(usage).getByText("unavailable")).toBeInTheDocument();
    expect(within(card).getByText("Total cost: $23.28–$23.45")).toBeInTheDocument();
    expect(within(card).getByText("An estimate at list prices as of Dec 10, 2026. A subscription plan does not pay per token.")).toBeInTheDocument();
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
    expect(await screen.findByText("Total cost: unknown: no price for model gpt-5")).toBeInTheDocument();
    expect(screen.queryByText(/An estimate at list prices/)).toBeNull();
  });

  it("formats the cost and short durations for the Polish locale", async () => {
    window.localStorage.setItem("locale", "pl");
    try {
      show("/delivery/execution?pr=10");
      const card = await screen.findByRole("region", { name: /Pull request #10/ });
      expect(within(card).getByText("Koszt łączny: 23,28 USD–23,45 USD")).toBeInTheDocument();
      expect(within(card).getAllByText("commity (koniec kroku, w przybliżeniu)")).toHaveLength(3);
    } finally {
      window.localStorage.removeItem("locale");
    }
  });

  it("shows the lean line and no data", async () => {
    show("/delivery/execution?pr=11");
    const card = await screen.findByRole("region", { name: /Pull request #11/ });
    expect(within(card).getByText("Round 2, verdict pass – from the lean path's review line.")).toBeInTheDocument();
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
    expect(within(card).getByText("Round 2, verdict pass with remarks – from the review comment.")).toBeInTheDocument();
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
