import { render, screen, within } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { describe, expect, it, vi } from "vitest";
import type { Dashboard } from "@/domain/dashboard";
import { changeSubject as subject, releaseChanges as changes } from "@/test/changes";
import { fixture } from "@/test/fixture";
import { App } from "./App";

// Overview's Release section (ADR-0062; spec 575): every change since the latest release in the
// data table, with the true total from the contract.

function show(path: string, dashboard: Dashboard = fixture()) {
  return render(<App initialPath={path} load={() => Promise.resolve(dashboard)} />);
}

function released(listed: number, total: number, tagged = true): Dashboard {
  return fixture((d) => {
    d.release.since = changes(listed);
    d.release.since_total = total;
    if (!tagged) d.release.latest = null;
  });
}

async function releaseTable() {
  return screen.findByRole("table", { name: "Changes since the release" });
}

/** The subjects of the table's body rows, in order. */
function subjects(table: HTMLElement): string[] {
  return within(table)
    .getAllByRole("row")
    .slice(1)
    .map((row) => within(row).getAllByRole("cell")[0]?.textContent ?? "");
}

describe("Overview release", () => {
  it("shows every change since the release in pages of 25 with the true total", async () => {
    show("/", released(59, 59));
    const table = await releaseTable();
    expect(screen.getByText("59 changes since")).toBeInTheDocument();
    expect(subjects(table)).toHaveLength(25);
    expect(subjects(table)[0]).toBe(subject(59));
    expect(screen.getByText("59 rows")).toBeInTheDocument();
    expect(screen.getByText("Page 1 of 3")).toBeInTheDocument();
    expect(within(table).getByRole("link", { name: `#${1059}` })).toHaveAttribute("href", "https://github.com/acme/demo-core/pull/1059");
  });

  it("opens a page from the URL", async () => {
    show("/?page=2", released(59, 59));
    const table = await releaseTable();
    expect(screen.getByText("Page 2 of 3")).toBeInTheDocument();
    expect(subjects(table)).toHaveLength(25);
    expect(subjects(table)[0]).toBe(subject(34));
    expect(subjects(table)[24]).toBe(subject(10));
  });

  it("filters by type and searches the subject from the URL", async () => {
    const filtered = show(`/?type=${encodeURIComponent(JSON.stringify(["fix"]))}`, released(59, 59));
    const fixes = subjects(await releaseTable());
    expect(fixes).toHaveLength(19); // 4, 7, …, 58: number % 3 === 1
    expect(fixes.every((subject) => subject.startsWith("fix: "))).toBe(true);
    filtered.unmount();
    show(`/?q=${encodeURIComponent(`#${142}`)}`, released(59, 59)); // the issue number of change 42
    expect(subjects(await releaseTable())).toEqual([subject(42)]);
  });

  it("offers the present types, then No type, and filters by the choice", async () => {
    show("/", released(59, 59));
    const table = await releaseTable();
    await userEvent.click(screen.getAllByRole("button", { name: /^Type/ })[0] as HTMLElement); // the filter, not the sort header
    const options = await screen.findAllByRole("menuitemcheckbox");
    expect(options.map((option) => option.textContent)).toEqual(["docs20", "feat19", "fix19", "No type1"]); // label and count
    await userEvent.click(screen.getByRole("menuitemcheckbox", { name: /^No type/ }));
    expect(subjects(table)).toEqual(["direct commit 1"]);
  });

  it("names a change without a type or a pull request", async () => {
    show(`/?type=${encodeURIComponent(JSON.stringify(["-"]))}`, released(59, 59));
    const table = await releaseTable();
    const [row] = within(table).getAllByRole("row").slice(1);
    expect(row).toBeDefined();
    if (!row) return;
    expect(within(row).getByText("direct commit 1")).toBeInTheDocument();
    expect(within(row).getByText("No type")).toBeInTheDocument();
    expect(within(row).getByText("–")).toBeInTheDocument();
    expect(within(row).queryByRole("link")).toBeNull();
  });

  it("keeps two changes whose short SHAs collide, each with its own row id", async () => {
    const errors = vi.spyOn(console, "error").mockImplementation(() => undefined);
    try {
      show(
        "/",
        fixture((d) => {
          d.release.since = changes(3).map((change) => ({ ...change, sha: "abcdef0" }));
          d.release.since_total = 3;
        }),
      );
      expect(subjects(await releaseTable())).toEqual([subject(3), subject(2), "direct commit 1"]);
      expect(errors.mock.calls.flat().join(" ")).not.toMatch(/same key/);
    } finally {
      errors.mockRestore();
    }
  });

  it("says when nothing changed, without a table", async () => {
    show("/", released(0, 0));
    expect(await screen.findByText("No change since the release.")).toBeInTheDocument();
    expect(screen.queryByRole("table", { name: "Changes since the release" })).toBeNull();
  });

  it("says when the list is cut, with a tag and without one", async () => {
    const tagged = show("/", released(1000, 1234));
    expect(await screen.findByText("Newest 1,000 of 1,234 changes since")).toBeInTheDocument();
    expect(screen.getByText("1,000 rows")).toBeInTheDocument();
    tagged.unmount();
    show("/", released(100, 140, false));
    expect(await screen.findByText("Newest 100 of 140 changes")).toBeInTheDocument();
    expect(screen.getByText("No release yet.")).toBeInTheDocument();
  });

  it("says it in Polish", async () => {
    window.localStorage.setItem("locale", "pl");
    try {
      show("/", released(100, 140, false));
      expect(await screen.findByText("Najnowsze 100 z 140 zmian")).toBeInTheDocument();
      expect(screen.getByRole("table", { name: "Zmiany od wydania" })).toBeInTheDocument();
    } finally {
      window.localStorage.removeItem("locale");
    }
  });
});

// Overview's blockers and progress (spec 643 US1): each blocker an exception with a tone icon and a tinted badge.
describe("Overview blockers", () => {
  async function blocked() {
    await screen.findByRole("heading", { level: 1, name: "Overview" });
    return screen.getByRole("heading", { name: "What blocks us" }).closest("section") as HTMLElement;
  }

  it("tints every closed gate destructive, except a clarification that is due", async () => {
    show("/");
    const section = await blocked();
    const due = within(section).getByText("blocks specify").closest("[data-tone]");
    const stage = within(section).getByText("blocks stage").closest("[data-tone]");
    expect(due).toHaveAttribute("data-tone", "warning");
    expect(stage).toHaveAttribute("data-tone", "destructive");
    expect(within(section).getByText(/needs-clarification item/)).toBeInTheDocument();
  });

  it("gives each failing pull request a Failing badge and its link", async () => {
    show("/");
    const section = await blocked();
    const failing = within(section).getAllByText("Failing");
    expect(failing).toHaveLength(2);
    for (const badge of failing) expect(badge.closest("[data-tone]")).toHaveAttribute("data-tone", "destructive");
    expect(within(section).getByRole("link", { name: /#30 / })).toBeInTheDocument();
    expect(within(section).getByRole("link", { name: /#33 / })).toBeInTheDocument();
  });

  it("marks the collisions a warning with their count and a link to Work", async () => {
    show("/");
    const section = await blocked();
    expect(within(section).getByText("2 collisions").closest("[data-tone]")).toHaveAttribute("data-tone", "warning");
    expect(within(section).getByRole("link", { name: "2 collisions between open pull requests" })).toHaveAttribute("href", "/work");
  });

  it("counts the decisions that wait and links each register filtered on proposed", async () => {
    show(
      "/",
      fixture((d) => {
        d.adrs = [
          { id: "ADR-0001", title: "a", status: "proposed", date: null, path: "docs/adr/ADR-0001-a.md", relations: [], cites: [] },
          { id: "ADR-0002", title: "b", status: "proposed", date: null, path: "docs/adr/ADR-0002-b.md", relations: [], cites: [] },
        ];
      }),
    );
    const section = await blocked();
    expect(within(section).getByText("3 decisions wait").closest("[data-tone]")).toHaveAttribute("data-tone", "warning");
    expect(within(section).getByRole("link", { name: "2 proposed ADRs" })).toHaveAttribute("href", "/decisions?status=%5B%22proposed%22%5D");
    expect(within(section).getByRole("link", { name: "1 proposed requirement" })).toHaveAttribute("href", "/requirements?status=%5B%22proposed%22%5D");
    // a register without a proposed row is left out
    expect(within(section).queryByRole("link", { name: /change request/ })).toBeNull();
  });

  it("says nothing blocks, untinted, when nothing does and no decision waits", async () => {
    show(
      "/",
      fixture((d) => {
        d.status.gates = [];
        d.github.pull_requests = d.github.pull_requests.map((pr) => ({ ...pr, checks: "success" }));
        d.collisions = [];
        d.requirements = d.requirements.map((row) => ({ ...row, status: "accepted" }));
      }),
    );
    const section = await blocked();
    expect(within(section).getByText("Nothing blocks the work.")).toBeInTheDocument();
    expect(section.querySelector("[data-tone]")).toBeNull();
  });

  it("draws each epic's progress as a bar with its count in words (spec 687)", async () => {
    show("/");
    await blocked();
    const bar = screen.getByRole("progressbar", { name: "Progress of E3" });
    expect(bar).toHaveAttribute("aria-valuenow", "25");
    expect(screen.getByText("1 of 4 items done")).toBeInTheDocument();
  });
});

describe("Overview epics and items (spec 687)", () => {
  it("lists the epics in progress by default, others by the filter in the URL", async () => {
    const view = show("/");
    expect(await screen.findByRole("button", { name: /^E3 ?Core v0\.2\.0$/ })).toBeInTheDocument();
    expect(screen.getByRole("button", { name: "In progress", pressed: true })).toBeInTheDocument();
    view.unmount();
    show("/?epics=done");
    expect(await screen.findByText("No epic is done.")).toBeInTheDocument();
  });

  it("expands an epic to its items with their states and links it to Plan", async () => {
    show("/");
    const trigger = await screen.findByRole("button", { name: /^E3 ?Core v0\.2\.0$/ });
    expect(screen.queryByText("Clean up the old formulas")).toBeNull();
    await userEvent.click(trigger);
    expect(await screen.findByText("Clean up the old formulas")).toBeInTheDocument();
    expect(screen.getByText("Document the formulas")).toBeInTheDocument();
    expect(screen.getByRole("link", { name: "Open on Plan" })).toHaveAttribute("href", expect.stringMatching(/^\/plan\?epic=/));
    expect(decodeURIComponent(screen.getByRole("link", { name: "Open on Plan" }).getAttribute("href") ?? "")).toContain('["E3"]');
  });

  it("expands a done epic too (AC US5/3)", async () => {
    show("/?epics=done", fixture((d) => Object.assign(d.items.find((item) => item.id === "E3")!, { state: "done" })));
    await userEvent.click(await screen.findByRole("button", { name: /^E3 ?Core v0\.2\.0$/ }));
    expect(await screen.findByText("Clean up the old formulas")).toBeInTheDocument();
  });

  it("no longer shows the current epic, the stage progress or the ready items (AC US5/5)", async () => {
    show("/");
    expect(await screen.findByRole("button", { name: /^E3 ?Core v0\.2\.0$/ })).toBeInTheDocument();
    expect(screen.queryByText("Current epic")).toBeNull();
    expect(screen.queryByText("Ready items")).toBeNull();
    expect(screen.queryByRole("progressbar", { name: "Progress of the current epic" })).toBeNull();
  });
});
