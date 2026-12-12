import { act, render, screen, waitFor, within } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { describe, expect, it, vi } from "vitest";
import type { Dashboard } from "@/domain/dashboard";
import { fixture } from "@/test/fixture";
import { type Budget, LiveError, type LiveSource, type Overlay } from "@/api/live";
import { App } from "./App";

// The graph's canvas needs a browser; its tests (Graph.test.tsx) cover it.
vi.mock("@/features/graph/GraphCanvas", () => ({ GraphCanvas: () => null }));

// The live layer in the provider and the views (US-41, ADR-0084): one read when a public
// snapshot arrives, later reads on "Refresh", the overlay in the document every view reads, a
// source label on each panel, and the previous source with a banner when a read fails.

const snapshot = (change?: (d: Dashboard) => void) =>
  fixture((d) => {
    d.generated.mode = "snapshot";
    d.generated.branch = "develop";
    d.generated.at = "2026-01-15T08:50:00Z";
    change?.(d);
  });

/** A live source that answers from a list: each read takes the next answer (an overlay or an error). */
function fakeSource(answers: (Overlay | LiveError)[], budget: Partial<Budget> = {}) {
  const read = vi.fn(async (): Promise<Overlay> => {
    const answer = answers.length > 1 ? answers.shift() : answers[0];
    if (!answer) throw new Error("no answer");
    if (answer instanceof LiveError) throw answer;
    return answer;
  });
  const source: LiveSource & { read: typeof read } = {
    parts: ["pull-requests"],
    applies: (base) => base.generated.mode === "snapshot" && base.repository.visibility === "public",
    budget: vi.fn(async () => ({ remaining: 60, reset: Date.now() + 3_600_000, needed: 9, ...budget })),
    read,
  };
  return source;
}

/** The snapshot's pull requests without #30 (merged since), with #31 failing and a new #50. */
function liveOverlay(base: Dashboard): Overlay {
  const kept = base.github.pull_requests.filter((pr) => pr.number !== 30).map((pr) => (pr.number === 31 ? { ...pr, checks: "failure" as const } : pr));
  const added = { ...kept[0]!, number: 50, title: "Opened after the snapshot", item: null, issue: null, branch: "feat/50-new", checks: "pending" as const };
  return { pullRequests: [...kept, added], truncated: false, at: Date.UTC(2026, 0, 15, 9, 5) };
}

function show(path: string, base: Dashboard, live: LiveSource) {
  return render(<App initialPath={path} load={() => Promise.resolve(base)} live={live} />);
}

describe("the live layer", () => {
  it("takes a live pull request's item and epic from the snapshot's issues (spec 620)", async () => {
    const base = snapshot();
    const [first] = base.github.pull_requests;
    const known = { ...first!, number: 51, title: "A fix of the Bug under US-04", issue: 21, item: null, branch: "fix/21-crash" };
    const unknown = { ...first!, number: 52, title: "A fix of a new Bug", issue: 999, item: null, branch: "fix/999-new" };
    show("/work", base, fakeSource([{ pullRequests: [...base.github.pull_requests, known, unknown], truncated: false, at: Date.UTC(2026, 0, 15, 9, 5) }]));
    const table = await screen.findByRole("table");
    const knownRow = (await within(table).findByText("A fix of the Bug under US-04")).closest("tr") as HTMLElement;
    expect(within(knownRow).getByRole("link", { name: "US-04: Edit formulas (ADR-0001)" })).toBeInTheDocument();
    expect(within(knownRow).getByRole("link", { name: "E3: Core v0.2.0" })).toBeInTheDocument();
    const unknownRow = within(table).getByText("A fix of a new Bug").closest("tr") as HTMLElement;
    // review, Spec Kit, item and epic come with the next snapshot
    expect(within(unknownRow).getAllByText("–, next snapshot")).toHaveLength(4);
  });

  it("leaves a live pull request of an unlisted issue out of an active filter (spec 620)", async () => {
    const base = snapshot();
    const [first] = base.github.pull_requests;
    const known = { ...first!, number: 51, title: "A fix of the Bug under US-04", issue: 21, item: null, branch: "fix/21-crash" };
    const unknown = { ...first!, number: 52, title: "A fix of a new Bug", issue: 999, item: null, branch: "fix/999-new" };
    show("/work?epic=E3", base, fakeSource([{ pullRequests: [known, unknown], truncated: false, at: Date.UTC(2026, 0, 15, 9, 5) }]));
    const table = await screen.findByRole("table");
    expect(await within(table).findByText("A fix of the Bug under US-04")).toBeInTheDocument();
    expect(within(table).queryByText("A fix of a new Bug")).toBeNull();
  });

  it("reads once on a public snapshot and shows the live pull requests", async () => {
    const base = snapshot();
    const live = fakeSource([liveOverlay(base)]);
    show("/work", base, live);
    expect(await screen.findByText("Opened after the snapshot")).toBeInTheDocument();
    expect(live.read).toHaveBeenCalledTimes(1);
    const table = screen.getByRole("table");
    const row = within(table).getByText("Opened after the snapshot").closest("tr");
    expect(row).not.toBeNull();
    expect(within(row as HTMLElement).getAllByText("–, next snapshot")).toHaveLength(2);
    // #30 merged since the snapshot; its row leaves with the table's exit animation.
    await waitFor(() => expect(within(table).queryByText(/#30/)).toBeNull());
    // The collision of #30 and #31 is hidden; the union of #31 and #32 stays (both still open).
    expect(screen.queryByText("#30 and #31 change the same files")).toBeNull();
    expect(screen.getByText("#31 and #32 share only union files")).toBeInTheDocument();
    // The pull requests panel says live, the collisions the snapshot.
    expect(screen.getByText(/^live, /)).toBeInTheDocument();
    expect(screen.getByText("Collisions with pull requests opened after the snapshot appear with the next snapshot.")).toBeInTheDocument();
    expect(screen.getAllByText(/snapshot of/).length).toBeGreaterThan(0);
  });

  it("counts live failing checks on the overview and labels the mixed panel with both sources", async () => {
    const base = snapshot();
    show("/", base, fakeSource([liveOverlay(base)]));
    expect(await screen.findByText(/#31 /)).toBeInTheDocument();
    const blocked = screen.getByRole("heading", { name: "What blocks us" }).closest("section") as HTMLElement;
    expect(within(blocked).getByText(/snapshot of .* · live, /)).toBeInTheDocument();
    expect(within(blocked).getByRole("button", { name: "Refresh" })).toBeEnabled();
  });

  it("reads again only on Refresh", async () => {
    const base = snapshot();
    const second = { ...liveOverlay(base), pullRequests: liveOverlay(base).pullRequests.map((pr) => ({ ...pr, title: `${pr.title} (again)` })) };
    const live = fakeSource([liveOverlay(base), second]);
    show("/work", base, live);
    await screen.findByText("Opened after the snapshot");
    await userEvent.click(screen.getByRole("button", { name: "Refresh" }));
    expect(await screen.findByText("Opened after the snapshot (again)")).toBeInTheDocument();
    expect(live.read).toHaveBeenCalledTimes(2);
    // The Refresh the user asked for is announced, even when the label's minute does not change.
    expect(screen.getByText(/^Pull requests read again at /)).toBeInTheDocument();
  });

  it("keeps the previous source and names the limit when a refresh fails", async () => {
    const base = snapshot();
    const reset = Date.now() + 3_600_000; // the button stays disabled until then
    const live = fakeSource([liveOverlay(base), new LiveError({ kind: "limit", status: 403, reset }, "limit")]);
    show("/work", base, live);
    await screen.findByText("Opened after the snapshot");
    await userEvent.click(screen.getByRole("button", { name: "Refresh" }));
    expect(await screen.findByText("GitHub's limit for reads without sign-in is used up")).toBeInTheDocument();
    expect(screen.getByText("Opened after the snapshot")).toBeInTheDocument(); // the previous live read stays
    expect(screen.getByRole("button", { name: "Refresh" })).toBeDisabled();
  });

  it.each([
    [new LiveError({ kind: "not-found", status: 404, reset: null }, "404"), "GitHub does not show this repository"],
    [new LiveError({ kind: "network", status: null, reset: null }, "network"), "GitHub could not be reached"],
    [new LiveError({ kind: "http", status: 502, reset: null }, "502"), "GitHub refused the live read"],
    [new LiveError({ kind: "unreadable", status: 200, reset: null }, "not JSON"), "GitHub's answer could not be read"],
  ])("falls back to the snapshot with a banner (%s)", async (error, title) => {
    const base = snapshot();
    show("/work", base, fakeSource([error]));
    expect(await screen.findByText(title)).toBeInTheDocument();
    expect(screen.queryByText(/live, /)).toBeNull();
    expect(screen.getAllByText(/snapshot of/).length).toBeGreaterThanOrEqual(2);
    expect(screen.getByRole("button", { name: "Refresh" })).toBeEnabled();
  });

  it("names a fault of the page itself, not GitHub's", async () => {
    const base = snapshot();
    const live = fakeSource([liveOverlay(base)]);
    live.read.mockRejectedValueOnce(new TypeError("x is undefined"));
    const error = vi.spyOn(console, "error").mockImplementation(() => undefined);
    show("/work", base, live);
    expect(await screen.findByText("The live read stopped on an error in this page")).toBeInTheDocument();
    expect(error).toHaveBeenCalled();
  });

  it("does not read when the budget does not cover a refresh", async () => {
    const base = snapshot();
    const live = fakeSource([liveOverlay(base)], { remaining: 3, needed: 9 });
    show("/work", base, live);
    expect(await screen.findByText("GitHub's limit for reads without sign-in is used up")).toBeInTheDocument();
    expect(live.read).not.toHaveBeenCalled();
    expect(screen.getByRole("button", { name: "Refresh" })).toBeDisabled();
    expect(screen.getByText(/^GitHub allows a new read at .+$/)).toBeInTheDocument();
  });

  it("never reads in the local mode or for a private repository", async () => {
    const live = fakeSource([liveOverlay(snapshot())]);
    const { unmount } = show("/work", fixture(), live);
    expect(await screen.findAllByText(/^local, .+$/)).not.toHaveLength(0);
    expect(screen.queryByRole("button", { name: "Refresh" })).toBeNull();
    unmount();
    show("/work", snapshot((d) => (d.repository.visibility = "private")), live);
    expect(await screen.findAllByText(/snapshot of/)).not.toHaveLength(0);
    await act(async () => undefined);
    expect(live.budget).not.toHaveBeenCalled();
    expect(live.read).not.toHaveBeenCalled();
  });

  it("labels every panel of every page", async () => {
    const base = snapshot();
    // The panels of each page: Overview's four sections, the board, Work's collisions and pull
    // requests, the graph, each register's table; My branch (local) its summary and three sections.
    const panels: [string, Dashboard, number][] = [
      ["/", base, 4],
      ["/plan", base, 1],
      ["/work", base, 2],
      ["/graph", base, 1],
      ["/requirements", base, 1],
      ["/decisions", base, 1],
      ["/changes", base, 1],
      ["/findings", base, 1],
      ["/branch", fixture(), 4],
    ];
    for (const [path, document, count] of panels) {
      const { container, unmount } = show(path, document, fakeSource([liveOverlay(base)]));
      await screen.findAllByText(document === base ? /snapshot of/ : /^local, /);
      expect(container.ownerDocument.querySelectorAll("[data-panel-source]"), path).toHaveLength(count);
      unmount();
    }
  });
});
