import { act, cleanup, render, screen, waitFor, within } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { describe, expect, it, vi } from "vitest";
import { DashboardProvider } from "@/api/provider";
import { useDashboard } from "@/api/dashboard";
import type { Dashboard } from "@/domain/dashboard";
import { fixture } from "@/test/fixture";
import { preloadDelivery } from "@/test/lazy";
import { jiraTracker } from "@/test/tracker";
import { App } from "./App";

preloadDelivery();

// The views of ADR-0062 on a dashboard.json built by the contract script (src/test/fixture.ts).

function show(path: string, dashboard: Dashboard = fixture()) {
  return render(<App initialPath={path} load={() => Promise.resolve(dashboard)} />);
}

describe("Overview", () => {
  it("shows where we are, what blocks and what comes next", async () => {
    show("/");
    expect(await screen.findByRole("heading", { level: 1, name: "Overview" })).toBeInTheDocument();
    expect(screen.getByText("KM3")).toHaveAttribute("aria-current", "step");
    expect(screen.getByText("Core v0.2.0")).toBeInTheDocument();
    expect(screen.getByText("1 of 4 items done")).toBeInTheDocument();
    expect(screen.getByText("clarification-due")).toBeInTheDocument();
    expect(screen.getByText("deferred-findings")).toBeInTheDocument();
    expect(screen.getAllByText("Failing")).toHaveLength(2);
    expect(screen.getByRole("link", { name: "2 collisions between open pull requests" })).toBeInTheDocument();
    expect(screen.getByRole("button", { name: /^E3 ?Core v0\.2\.0$/ })).toBeInTheDocument(); // the epics panel (spec 687)
    expect(screen.getByText(/v0\.1\.0/)).toBeInTheDocument();
    expect(screen.getByText("5 changes since")).toBeInTheDocument();
  });

  it("shows the current branch's step locally", async () => {
    const { container } = show("/");
    // Outside the repository line under the header, which names the branch too (spec 579).
    expect((await screen.findAllByText("feat/4-edit-formulas")).filter((element) => !element.closest("[data-repository-line]"))).toHaveLength(1);
    expect(container.ownerDocument.querySelector('[data-sidebar="footer"]')).toBeNull(); // no made-up account
    expect(screen.getByRole("link", { name: "Open my branch" })).toBeInTheDocument();
  });

  it("names a missing GitHub instead of failing", async () => {
    show("/", fixture((d) => Object.assign(d.github, { available: false, reason: "offline", pull_requests: [] })));
    expect(await screen.findByText("GitHub data is unavailable")).toBeInTheDocument();
    expect(screen.getByText(/offline/)).toBeInTheDocument();
  });

  it("shows no cut-list notice when every GitHub list is complete (spec 601)", async () => {
    show("/");
    expect(await screen.findByRole("heading", { level: 1, name: "Overview" })).toBeInTheDocument();
    expect(screen.queryByText(/GitHub has more/)).toBeNull();
    expect(screen.queryByText(/Not every changed file/)).toBeNull();
  });

  it("names each cut GitHub list, pull requests first (spec 601)", async () => {
    show("/", fixture((d) => Object.assign(d.github, { truncated: true, cut: { pull_requests: true, issues: true, files: [30, 33] } })));
    const first = await screen.findByText("GitHub has more open pull requests than the 100 shown here.");
    expect(screen.getByText("Some GitHub lists are incomplete")).toBeInTheDocument();
    const lines = within(first.closest("ul")!).getAllByRole("listitem").map((line) => line.textContent);
    expect(lines).toEqual([
      "GitHub has more open pull requests than the 100 shown here.",
      "Not every changed file of pull requests #30, #33 is listed; their collisions may be incomplete.",
      "GitHub has more open issues than the 200 read here; some bugs and deferred findings may be missing.",
    ]);
  });

  it("names each cut GitHub list in Polish (spec 601)", async () => {
    window.localStorage.setItem("locale", "pl");
    try {
      show("/", fixture((d) => Object.assign(d.github, { truncated: true, cut: { pull_requests: true, issues: true, files: [30] } })));
      expect(await screen.findByText("Niektóre listy z GitHuba są niepełne")).toBeInTheDocument();
      expect(screen.getByText("GitHub ma więcej otwartych pull requestów niż 100 pokazanych tutaj.")).toBeInTheDocument();
      expect(screen.getByText("Nie wszystkie zmienione pliki pull requesta #30 są na liście; jego kolizje mogą być niepełne.")).toBeInTheDocument();
      expect(
        screen.getByText("GitHub ma więcej otwartych zgłoszeń niż 200 odczytanych tutaj; części błędów i odroczonych uwag może brakować."),
      ).toBeInTheDocument();
    } finally {
      window.localStorage.removeItem("locale");
    }
  });
});

describe("Plan", () => {
  it("shows every open item by its live state whatever its horizon (spec 687)", async () => {
    show("/plan");
    const defined = await screen.findByRole("region", { name: /^Defined/ });
    expect(within(defined).getByText("Document the formulas")).toBeInTheDocument();
    const toDo = screen.getByRole("region", { name: /^To do/ });
    expect(within(toDo).getByText("Export formulas")).toBeInTheDocument(); // Next, no horizon chosen
    expect(within(toDo).getByText("needs clarification")).toBeInTheDocument();
    const inProgress = screen.getByRole("region", { name: /^In progress/ });
    expect(within(inProgress).getByText("Later formulas")).toBeInTheDocument();
    const inReview = screen.getByRole("region", { name: /^In review/ });
    expect(within(inReview).getByRole("link", { name: "PR #30" })).toHaveAttribute("href", "https://github.com/acme/demo-core/pull/30");
    const done = screen.getByRole("region", { name: /^Done/ });
    expect(within(done).getByText("Rounding error")).toBeInTheDocument(); // Bug #24, merged after v0.1.0
    expect(within(done).queryByText("Clean up the old formulas")).toBeNull(); // dropped, no merge
    // the deferred-findings Task #20 is counted, not shown; no horizon toggle, no current epics
    expect(screen.getByText("1 deferred-findings Task is not shown.")).toBeInTheDocument();
    expect(screen.getByRole("link", { name: "See deferred findings" })).toHaveAttribute("href", "/findings");
    expect(screen.queryByText("Deferred review findings of #10")).toBeNull();
    expect(screen.queryByText(/Current epic/)).toBeNull();
    expect(within(inReview).getAllByText("Epic E3")).toHaveLength(3);
    expect(within(inProgress).getByText("No epic")).toBeInTheDocument();
  });

  it("shows each item's live state with one status line (spec 622)", async () => {
    show("/plan");
    const inReview = await screen.findByRole("region", { name: /^In review/ });
    // US-04: its pull requests fail, claimed by alice; T-05: a draft whose checks run; the Bug #21 by #31's body
    const lines = [...inReview.querySelectorAll("[data-status-line]")].map((line) => line.textContent);
    expect(lines).toEqual(["checks failing@alice", "checks running", "checks passing"]);
    expect(within(inReview).getByText("checks failing").closest("[data-tone]")).toHaveAttribute("data-tone", "destructive");
    expect(within(inReview).getByText("#21")).toBeInTheDocument();
    expect(within(inReview).getByRole("img", { name: "Bug" })).toBeInTheDocument();
    const inProgress = screen.getByRole("region", { name: /^In progress/ });
    expect(within(inProgress).getByText("branch")).toBeInTheDocument(); // US-06 by its work branch
    expect(within(inReview).getByLabelText("3 items")).toHaveTextContent("3");
    expect(within(inProgress).getByLabelText("1 item")).toHaveTextContent("1");
    const defined = screen.getByRole("region", { name: /^Defined/ });
    expect(defined.querySelector("[data-status-line]")).toBeNull();
    expect(document.querySelector('[data-status-line] [data-tone="warning"]')).toBeNull();
  });

  it("filters by horizon, epic and type in the URL (spec 687)", async () => {
    const next = show("/plan?horizon=Next");
    const toDo = await screen.findByRole("region", { name: /^To do/ });
    expect(within(toDo).getByText("Export formulas")).toBeInTheDocument();
    expect(within(screen.getByRole("region", { name: /^In review/ })).getByText("No item here matches the filters.")).toBeInTheDocument();
    expect(screen.getByRole("button", { name: "Reset" })).toBeInTheDocument();
    next.unmount();
    show('/plan?epic=E3&type=["Bug"]');
    const inReview = await screen.findByRole("region", { name: /^In review/ });
    expect(within(inReview).getByText("Crash")).toBeInTheDocument();
    expect(within(inReview).queryByText("Accept ADR-0001")).toBeNull();
    expect(within(screen.getByRole("region", { name: /^In progress/ })).getByText("No item here matches the filters.")).toBeInTheDocument();
  });

  it("ignores filter values the document does not know and shows the whole board (spec 687 AC US2/5)", async () => {
    show('/plan?epic=["E99"]&horizon=["Soon"]&type=["Epic"]&done=v9');
    const inReview = await screen.findByRole("region", { name: /^In review/ });
    expect(within(inReview).getByLabelText("3 items")).toBeInTheDocument();
    expect(screen.queryByRole("button", { name: "Reset" })).toBeNull();
    expect(within(screen.getByRole("region", { name: /^Done/ })).getByRole("combobox", { name: "Done in" })).toHaveTextContent("Since v0.1.0");
  });

  it("offers to clear the filters when no card matches them (UX-STATE-02)", async () => {
    show('/plan?epic=["none"]&type=["Bug"]');
    expect(await screen.findByText("No item matches the epic, horizon and type filters.")).toBeInTheDocument();
    await userEvent.click(screen.getByRole("button", { name: "Clear filters" }));
    expect(await screen.findByRole("region", { name: /^In review/ })).toBeInTheDocument();
  });

  it("names a deferred row's state under To do (spec 687 AC US1/3)", async () => {
    show("/plan", fixture((d) => Object.assign(d.items.find((item) => item.id === "US-07")!, { state: "deferred", row_state: "deferred" })));
    const toDo = await screen.findByRole("region", { name: /^To do/ });
    expect(within(toDo).getByText("deferred")).toBeInTheDocument();
  });

  it("shows the Done column for a period in the URL (spec 687)", async () => {
    const view = show("/plan");
    const done = await screen.findByRole("region", { name: /^Done/ });
    expect(within(done).getByRole("combobox", { name: "Done in" })).toHaveTextContent("Since v0.1.0");
    view.unmount();
    show("/plan?done=7");
    const week = await screen.findByRole("region", { name: /^Done/ });
    expect(within(week).getByRole("combobox", { name: "Done in" })).toHaveTextContent("Last 7 days");
    expect(within(week).getByText("Nothing was done in this period.")).toBeInTheDocument(); // #24 merged 8 days before the document
  });

  it("marks a card that waits for an unfinished item (spec 687)", async () => {
    show(
      "/plan",
      fixture((d) => {
        d.items.find((item) => item.id === "US-07")!.after = ["US-06", "US-08"];
      }),
    );
    const toDo = await screen.findByRole("region", { name: /^To do/ });
    const card = within(toDo).getByText("Export formulas").closest("[data-waits]") as HTMLElement;
    expect(card).toHaveClass("border-dashed");
    expect(within(card).getByText("Waits for")).toBeInTheDocument();
    expect(within(card).getByText("US-06")).toBeInTheDocument();
    expect(within(card).queryByText("US-08")).toBeNull(); // done: not a wait
  });

  it("names a work branch, a running session and a stale claim (spec 622)", async () => {
    show(
      "/plan?horizon=Next",
      fixture((d) => {
        const six = d.issues.find((i) => i.number === 6)!;
        six.signals = { ...six.signals, claim: ["carol"], stale_claim: true };
      }),
    );
    const inProgress = await screen.findByRole("region", { name: /^In progress/ });
    expect(within(inProgress).getByText("claim stale").closest("[data-tone]")).toHaveAttribute("data-tone", "warning");
    expect(within(inProgress).getByText("@carol")).toBeInTheDocument();
    cleanup();
    show("/plan?horizon=Next");
    const branch = within(await screen.findByRole("region", { name: /^In progress/ })).getByText("feat/6-later-formulas");
    expect(branch).toHaveClass("font-mono");
    cleanup();
    show(
      "/plan?horizon=Next",
      fixture((d) => {
        d.issues.find((i) => i.number === 6)!.signals.session = "running";
      }),
    );
    expect(within(await screen.findByRole("region", { name: /^In progress/ })).getByText("session running")).toBeInTheDocument();
  });
});

describe("Work in progress", () => {
  it("lists the open pull requests and their collisions", async () => {
    show("/work");
    expect(await screen.findByText("#30 and #31 change the same files")).toBeInTheDocument();
    expect(screen.getByText("#30 and #33 work on US-04")).toBeInTheDocument();
    expect(screen.getByText("#31 and #32 share only union files")).toBeInTheDocument();
    const table = screen.getByRole("table");
    expect(within(table).getByText("pass with remarks, round 2")).toBeInTheDocument();
    expect(within(table).getByText("spec, plan, tasks")).toBeInTheDocument();
    expect(within(table).getByText("Lean path")).toBeInTheDocument();
    expect(within(table).getAllByText("Failing")).toHaveLength(2);
  });
});

describe("Registers", () => {
  it("lists requirements, decisions, change requests and deferred findings", async () => {
    const { unmount } = show("/requirements");
    expect(await screen.findByText("Formulas")).toBeInTheDocument();
    expect(screen.queryByText(/→/)).toBeNull(); // one-word statuses (spec 576)
    const old = screen.getByText("Old formulas").closest("tr") as HTMLElement;
    expect(within(old).getByText("deprecated")).toBeInTheDocument();
    expect(within(old).getByText("replaced by")).toBeInTheDocument();
    expect(within(old).getByRole("link", { name: "Open FR-90 in the graph" })).toHaveAttribute("href", expect.stringMatching(/graph\?node=FR-90$/));
    expect(within(old).getByRole("link", { name: "Open CR-001 in the graph" })).toBeInTheDocument();
    const formulas = screen.getByText("Formulas").closest("tr") as HTMLElement;
    expect(within(formulas).getByRole("link", { name: "ADR-0001" })).toHaveAttribute("href", expect.stringMatching(/\/blob\/.+\/docs\/adr\/ADR-0001-formulas-as-data\.md$/));
    unmount();
    const decisions = show("/decisions");
    expect(await screen.findByText("Formulas as data")).toBeInTheDocument();
    expect(screen.getByRole("columnheader", { name: /Relations/ })).toBeInTheDocument();
    decisions.unmount();
    const changes = show("/changes");
    expect(await screen.findByText("Formulas replace old formulas")).toBeInTheDocument();
    expect(screen.queryByRole("columnheader", { name: /Issue|Requirements/ })).toBeNull(); // merged into Relations
    const change = screen.getByText("Formulas replace old formulas").closest("tr") as HTMLElement;
    expect(within(change).getByRole("link", { name: "Open FR-91 in the graph" })).toBeInTheDocument();
    expect(within(change).getByRole("link", { name: "#5" })).toHaveAttribute("href", "https://github.com/acme/demo-core/issues/5");
    changes.unmount();
    show("/findings");
    expect(await screen.findByText("Deferred review findings of #10")).toBeInTheDocument();
  });
});

// spec 643 US2: tints only on what waits, retired IDs muted and struck, findings per severity
describe("Register status semantics", () => {
  it("tints only proposed, needs-clarification and blocked, and strikes a retired ID", async () => {
    show("/requirements");
    expect(await screen.findByText("Formulas")).toBeInTheDocument();
    const tones = Object.fromEntries(
      [...document.querySelectorAll("tbody [data-tone]")].map((badge) => [badge.textContent ?? "", badge.getAttribute("data-tone")]),
    );
    expect(tones).toEqual({ proposed: "warning", accepted: "success", deprecated: "neutral" });
    const old = screen.getByText("Old formulas").closest("tr") as HTMLElement;
    const id = within(old).getByText("FR-91");
    expect(id.closest(".line-through")).not.toBeNull();
    const current = screen.getByText("Formulas").closest("tr") as HTMLElement;
    expect(within(current).getByText("FR-90").closest(".line-through")).toBeNull();
  });

  it("shows each deferred issue's severities with their counts, P0 to P3, and a dash without a table", async () => {
    show(
      "/findings",
      fixture((d) => {
        d.github.deferred = [
          { number: 20, title: "Deferred review findings of #10", url: "u20", findings: { P0: 0, P1: 1, P2: 0, P3: 2 } },
          { number: 24, title: "Deferred review findings of #12", url: "u24", findings: null },
          { number: 25, title: "Deferred review findings of #13", url: "u25" },
        ];
      }),
    );
    const first = (await screen.findByText("Deferred review findings of #10")).closest("tr") as HTMLElement;
    expect(within(first).getAllByText(/^P\d$/).map((badge) => badge.textContent)).toEqual(["P1", "P3"]);
    expect(within(first).getByText("P1")).toHaveAttribute("data-priority", "P1");
    expect(within(first).getByText("×1")).toBeInTheDocument();
    expect(within(first).getByText("×2")).toBeInTheDocument();
    for (const title of ["Deferred review findings of #12", "Deferred review findings of #13"]) {
      const row = screen.getByText(title).closest("tr") as HTMLElement;
      expect(within(row).getByText("–")).toBeInTheDocument();
    }
    expect(screen.getByRole("columnheader", { name: /Severity/ })).toBeInTheDocument();
  });
});

describe("Register severity sort (spec 643)", () => {
  it("sorts the deferred issues by their highest severity", async () => {
    show(
      "/findings?sort=severity",
      fixture((d) => {
        d.github.deferred = [
          { number: 20, title: "Deferred review findings of #10", url: "u20", findings: { P0: 0, P1: 1, P2: 0, P3: 2 } },
          { number: 24, title: "Deferred review findings of #12", url: "u24", findings: null },
          { number: 26, title: "Deferred review findings of #14", url: "u26", findings: { P0: 1, P1: 0, P2: 0, P3: 0 } },
        ];
      }),
    );
    const table = await screen.findByRole("table", { name: "Deferred findings" });
    const titles = within(table)
      .getAllByRole("row")
      .slice(1)
      .map((row) => within(row).getByText(/^Deferred review findings/).textContent);
    expect(titles).toEqual(["Deferred review findings of #14", "Deferred review findings of #10", "Deferred review findings of #12"]);
  });
});

describe("Register search and filters", () => {
  it("finds a requirement by its Source and lists the statuses present in lifecycle order", async () => {
    show("/requirements");
    expect(await screen.findByText("Formulas")).toBeInTheDocument();
    await userEvent.type(screen.getByRole("searchbox"), "CR-001");
    await waitFor(() => expect(screen.queryByText("Formulas")).toBeNull());
    expect(screen.getByText("Old formulas")).toBeInTheDocument();
    await userEvent.clear(screen.getByRole("searchbox"));
    await userEvent.click(screen.getAllByRole("button", { name: /^Status/ })[0] as HTMLElement);
    const options = (await screen.findAllByRole("menuitemcheckbox")).map((option) => option.textContent ?? "");
    expect(options.map((label) => label.replace(/\d+$/, ""))).toEqual(["proposed", "accepted", "deprecated"]);
  });
});

describe("My branch", () => {
  it("shows the Spec Kit step, the artefacts and the next command", async () => {
    show("/branch");
    const current = await screen.findByText("Implement");
    expect(current.closest("li")).toHaveAttribute("aria-current", "step");
    expect(screen.getByText("spec.md: present")).toBeInTheDocument();
    expect(screen.getByText("review.md: missing")).toBeInTheDocument();
    expect(screen.getAllByText("2 of 3 tasks done").length).toBeGreaterThan(0);
    expect(screen.getAllByText("speckit-implement").length).toBeGreaterThan(0);
  });

  it("shows the review round and its open blocking findings", async () => {
    show(
      "/branch",
      fixture((d) => {
        if (d.status.feature) d.status.feature.review = { round: 2, covers_head: false, blocking: ["R2-1"] };
      }),
    );
    expect(await screen.findByText("Review round 2")).toBeInTheDocument();
    expect(screen.getByText("does not cover HEAD")).toBeInTheDocument();
    expect(screen.getByText("Open P0/P1: R2-1")).toBeInTheDocument();
  });

  it("is only in the local mode", async () => {
    show("/branch", fixture((d) => (d.generated.mode = "snapshot")));
    expect(await screen.findByText("Only in the local mode")).toBeInTheDocument();
    expect(screen.queryAllByRole("link", { name: "My branch" }).filter((link) => link.tagName === "A")).toHaveLength(0);
  });
});

describe("states", () => {
  it("offers a retry when the document cannot be read", async () => {
    const load = vi.fn<() => Promise<Dashboard>>().mockRejectedValueOnce(new Error("HTTP 404")).mockResolvedValue(fixture());
    render(<App initialPath="/" load={load} />);
    expect(await screen.findByText("The dashboard could not be loaded")).toBeInTheDocument();
    expect(screen.getByRole("heading", { level: 1, name: "Overview" })).toBeInTheDocument();
    expect(screen.getByText(/start/)).toHaveTextContent("Locally, start factory dashboard again in the repository.");
    await userEvent.click(screen.getByRole("button", { name: "Try again" }));
    expect(await screen.findByRole("heading", { level: 1, name: "Overview" })).toBeInTheDocument();
  });

  it("keeps the last state and says so when a refresh fails", async () => {
    vi.useFakeTimers({ shouldAdvanceTime: true });
    try {
      const load = vi.fn<() => Promise<Dashboard>>().mockResolvedValueOnce(fixture()).mockRejectedValue(new Error("HTTP 500"));
      render(<App initialPath="/" load={load} />);
      expect(await screen.findByRole("heading", { level: 1, name: "Overview" })).toBeInTheDocument();
      await act(async () => vi.advanceTimersByTime(5_000));
      expect(await screen.findByText("The latest refresh failed")).toBeInTheDocument();
      expect(screen.getByText(/the page keeps trying/)).toBeInTheDocument();
      expect(screen.getByRole("heading", { level: 1, name: "Overview" })).toBeInTheDocument();
    } finally {
      vi.useRealTimers();
    }
  });

  it("shows an unknown address inside the app", async () => {
    show("/nowhere");
    expect(await screen.findByText("Page not found")).toBeInTheDocument();
  });

  it("switches to Polish and remembers it", async () => {
    show("/");
    await userEvent.click(await screen.findByRole("button", { name: "PL, Polski" }));
    expect(await screen.findByRole("heading", { level: 1, name: "Przegląd" })).toBeInTheDocument();
    expect(window.localStorage.getItem("locale")).toBe("pl");
  });
});

describe("refresh", () => {
  function Probe() {
    const { data } = useDashboard();
    return <p>{data?.generated.head}</p>;
  }

  it("reloads every interval in the local mode while the tab is visible", async () => {
    vi.useFakeTimers();
    try {
      const load = vi.fn(() => Promise.resolve(fixture()));
      render(
        <DashboardProvider load={load} interval={5_000}>
          <Probe />
        </DashboardProvider>,
      );
      await act(async () => undefined);
      expect(load).toHaveBeenCalledTimes(1);
      await act(async () => vi.advanceTimersByTime(5_000));
      expect(load).toHaveBeenCalledTimes(2);
      expect(screen.getByText(fixture().generated.head ?? "")).toBeInTheDocument();
      vi.spyOn(document, "visibilityState", "get").mockReturnValue("hidden");
      await act(async () => vi.advanceTimersByTime(15_000));
      expect(load).toHaveBeenCalledTimes(2);
    } finally {
      vi.useRealTimers();
    }
  });

  it("reads a snapshot once", async () => {
    vi.useFakeTimers();
    try {
      const load = vi.fn(() => Promise.resolve(fixture((d) => (d.generated.mode = "snapshot"))));
      render(
        <DashboardProvider load={load} interval={5_000}>
          <Probe />
        </DashboardProvider>,
      );
      await act(async () => undefined);
      await act(async () => vi.advanceTimersByTime(20_000));
      expect(load).toHaveBeenCalledTimes(1);
    } finally {
      vi.useRealTimers();
    }
  });
});

describe("the Jira key after the item and the epic on Work (spec 621)", () => {
  it("links registered items and epics to their tickets and leaves the others alone", async () => {
    show("/work", fixture((d) => (d.tracker = jiraTracker())));
    const table = await screen.findByRole("table", { name: "Open pull requests" });
    expect(within(table).getAllByRole("link", { name: "Jira ticket FIN-2" })[0]).toHaveAttribute("href", "https://example.atlassian.net/browse/FIN-2");
    expect(within(table).getAllByRole("link", { name: "Jira ticket FIN-1" })).toHaveLength(4); // E3 on every row
    const task = (await screen.findByRole("link", { name: "#32" })).closest("tr") as HTMLElement;
    expect(within(task).getByRole("link", { name: /^T-05: / })).toBeInTheDocument();
    expect(within(task).getAllByRole("link", { name: /^Jira ticket / })).toHaveLength(1); // E3's only: T-05 has no key
    expect(screen.queryByText(/^Jira keys:/)).toBeNull();
  });

  it("says once why the keys are missing", async () => {
    show("/work", fixture((d) => (d.tracker = jiraTracker("offline"))));
    expect(await screen.findByText("Jira keys: offline")).toBeInTheDocument();
    expect(screen.queryByRole("link", { name: /^Jira ticket / })).toBeNull();
    expect(screen.getAllByRole("link", { name: "E3: Core v0.2.0" })).toHaveLength(4);
  });

  it("shows no notice for an available map that holds no key yet", async () => {
    show("/work", fixture((d) => (d.tracker = { ...jiraTracker(), tickets: {} })));
    await screen.findByRole("table", { name: "Open pull requests" });
    expect(screen.queryByRole("link", { name: /^Jira ticket / })).toBeNull();
    expect(screen.queryByText(/^Jira keys:/)).toBeNull();
  });

  it("shows no key and no notice without a tracker", async () => {
    show("/work");
    await screen.findByRole("table", { name: "Open pull requests" });
    expect(screen.queryByRole("link", { name: /^Jira ticket / })).toBeNull();
    expect(screen.queryByText(/^Jira keys:/)).toBeNull();
  });
});

describe("item and epic of each pull request (spec 620)", () => {
  /** The body rows of the open pull requests' table, by their number. */
  async function workRows() {
    const table = await screen.findByRole("table", { name: "Open pull requests" });
    return within(table)
      .getAllByRole("row")
      .slice(1)
      .map((row) => row.textContent ?? "");
  }

  it("shows the item and the epic with links to their issues", async () => {
    show("/work");
    const table = await screen.findByRole("table", { name: "Open pull requests" });
    expect(within(table).getAllByRole("link", { name: "US-04: Edit formulas (ADR-0001)" })[0]).toHaveAttribute(
      "href",
      "https://github.com/acme/demo-core/issues/4",
    );
    expect(within(table).getAllByRole("link", { name: "E3: Core v0.2.0" })).toHaveLength(4);
    // #31's issue #7 has no roadmap row: the issue is its own item, under E3.
    expect(within(table).getByRole("link", { name: "#7: Export formulas" })).toHaveAttribute("href", "https://github.com/acme/demo-core/issues/7");
  });

  it("shows – for a pull request whose branch names no issue", async () => {
    show("/work", fixture((d) => Object.assign(d.github.pull_requests[3]!, { issue: null, item: null, branch: "dependabot/npm/vite" })));
    const row = (await screen.findByRole("link", { name: "#33" })).closest("tr") as HTMLElement;
    // the Spec Kit cell and the two owner cells; no link to an issue
    expect(within(row).getAllByText("–")).toHaveLength(3);
    expect(within(row).queryAllByRole("link", { name: /issue|^US-|^E\d|^#\d+:/ })).toHaveLength(0);
  });

  it("filters by epic and by item from the URL, one value or a list", async () => {
    const view = show('/work?item=["US-04"]');
    await waitFor(async () => expect((await workRows()).map((text) => text.slice(0, 3))).toEqual(["#30", "#33"]));
    view.unmount();
    const single = show("/work?item=T-05");
    await waitFor(async () => expect((await workRows()).map((text) => text.slice(0, 3))).toEqual(["#32"]));
    single.unmount();
    show("/work?epic=E3");
    await waitFor(async () => expect(await workRows()).toHaveLength(4));
  });

  it("finds a pull request by its item or epic label in the search box", async () => {
    const view = show("/work?q=T-05");
    await waitFor(async () => expect((await workRows()).map((text) => text.slice(0, 3))).toEqual(["#32"]));
    view.unmount();
    show("/work?q=E3");
    await waitFor(async () => expect(await workRows()).toHaveLength(4));
  });

  it("keeps a known item without open pull requests and drops an unknown one", async () => {
    const view = show("/work?item=US-06");
    expect(await screen.findByText("No results")).toBeInTheDocument();
    expect(screen.getByRole("button", { name: /Item.*US-06/ })).toBeInTheDocument();
    view.unmount();
    show("/work?item=US-99");
    await waitFor(async () => expect(await workRows()).toHaveLength(4));
  });

  it("leaves a pull request without an issue out of an active filter", async () => {
    show(
      "/work?epic=E3",
      fixture((d) => Object.assign(d.github.pull_requests[3]!, { issue: null, item: null, branch: "dependabot/npm/vite" })),
    );
    await waitFor(async () => expect((await workRows()).map((text) => text.slice(0, 3))).toEqual(["#30", "#31", "#32"]));
  });

  it("links an item's card on Plan to its open pull requests on Work", async () => {
    show("/plan", fixture((d) => Object.assign(d.github.pull_requests[3]!, { issue: 21, branch: "fix/21-crash" })));
    const inReview = await screen.findByRole("region", { name: /^In review/ });
    const link = within(inReview).getByRole("link", { name: "Open pull requests: 2" });
    // #33 is the fix of the Bug #21 under US-04 here: it counts for US-04 too
    expect(link.getAttribute("href")).toMatch(/^\/work\?item=/);
    expect(decodeURIComponent(link.getAttribute("href") ?? "")).toContain('["US-04"]');
    // T-10 owns no open pull request: no line.
    const defined = screen.getByRole("region", { name: /^Defined/ });
    expect(within(defined).queryByText(/Open pull requests/)).toBeNull();
  });
});
