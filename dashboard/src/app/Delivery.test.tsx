import { render, screen, within } from "@testing-library/react";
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
    expect(within(steps).getAllByText("commits, approximate")).toHaveLength(3);
    expect(within(card).getByText("aaaaaaa")).toBeInTheDocument();
    const usage = within(card).getByRole("table", { name: "Agent usage" });
    expect(within(usage).getByText("100")).toBeInTheDocument();
    expect(within(usage).getByText("unavailable")).toBeInTheDocument();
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
        if (fact) fact.usage = { source: null, reason: "the record is invalid: head is not a full SHA", head: null, measured_at: null, tools: [], steps: null };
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
