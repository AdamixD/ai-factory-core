import { render, screen, within } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { describe, expect, it, vi } from "vitest";
import type { Change, Dashboard } from "@/domain/dashboard";
import { fixture } from "@/test/fixture";
import { App } from "./App";

// Overview's Release section (ADR-0062; spec 575): every change since the latest release in the
// data table, with the true total from the contract.

function show(path: string, dashboard: Dashboard = fixture()) {
  return render(<App initialPath={path} load={() => Promise.resolve(dashboard)} />);
}

const TYPES = ["feat", "fix", "docs"] as const;
const typeOf = (n: number): string => TYPES[n % 3] ?? "feat";

/** The subject of change `n` (built, not written out: `#` and three digits would read as a colour literal). */
const subject = (n: number) => `${typeOf(n)}: #${100 + n} change ${n} (#${1000 + n})`;

/** `n` changes, newest first: change n is `<type>: #<100 + n> change <n> (#<1000 + n>)`; change 1 is a direct commit. */
function changes(n: number): Change[] {
  return Array.from({ length: n }, (_, index) => {
    const number = n - index;
    const day = String(1 + (number % 28)).padStart(2, "0");
    if (number === 1) {
      return { date: `2026-11-${day}T10:00:00Z`, issue: null, pull_request: null, sha: "0000001", subject: "direct commit 1", type: null };
    }
    return {
      date: `2026-11-${day}T10:00:00Z`,
      issue: 100 + number,
      pull_request: 1000 + number,
      sha: String(number).padStart(7, "0"),
      subject: subject(number),
      type: typeOf(number),
    };
  });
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
