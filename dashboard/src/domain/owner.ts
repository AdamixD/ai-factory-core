// The item and the epic that own an issue, and so a pull request (spec 620, FR-33, FR-37). The
// contract computes them (`issues`, scripts/factory_dashboard.py `issue_owners`); these helpers only
// look them up, name them and list the values the Item and Epic filters offer.

import type { Dashboard, Issue, OwnerRef, PullRequest } from "./dashboard";

/** What owns a pull request: its item and epic; `pending` when only the next snapshot knows its issue (a live pull request). */
export type Owner = { kind: "known"; item: OwnerRef; epic: OwnerRef | null } | { kind: "pending" } | { kind: "none" };

const maps = new WeakMap<readonly Issue[], Map<number, Issue>>();

/** The document's issues by number, built once per list (the live overlay keeps the snapshot's list). */
export function issuesByNumber(dashboard: Dashboard): Map<number, Issue> {
  let found = maps.get(dashboard.issues);
  if (!found) {
    found = new Map(dashboard.issues.map((issue) => [issue.number, issue]));
    maps.set(dashboard.issues, found);
  }
  return found;
}

/** The owner of an issue: none without an issue, pending when the document does not list it. */
export function ownerOf(dashboard: Dashboard, issue: number | null): Owner {
  if (issue === null) return { kind: "none" };
  const found = issuesByNumber(dashboard).get(issue);
  return found ? { kind: "known", item: found.item, epic: found.epic } : { kind: "pending" };
}

/** How an item or an epic is named and filtered: its roadmap ID, or `#N` without a row. */
export function refLabel(ref: OwnerRef): string {
  return ref.id ?? `#${ref.issue}`;
}

/** The title of an item or an epic: its roadmap row's, else its issue's (empty when neither is known). */
export function refTitle(dashboard: Dashboard, ref: OwnerRef): string {
  const row = ref.id ? dashboard.items.find((item) => item.id === ref.id) : undefined;
  return row?.title || issuesByNumber(dashboard).get(ref.issue)?.title || "";
}

/** The filter values of an owner: the item's and the epic's labels, "" when there is none. */
export function ownerValues(owner: Owner): { item: string; epic: string } {
  if (owner.kind !== "known") return { item: "", epic: "" };
  return { item: refLabel(owner.item), epic: owner.epic ? refLabel(owner.epic) : "" };
}

/** Every value the Item and Epic filters accept from the URL: the roadmap IDs and `#N` of the listed issues. */
export function knownOwnerValues(dashboard: Dashboard): Set<string> {
  return new Set([...dashboard.items.map((item) => item.id), ...dashboard.issues.map((issue) => `#${issue.number}`)]);
}

const byLabel = new Intl.Collator("en", { numeric: true });

/**
 * The options of an Item or Epic filter: the values of the table's rows, plus the chosen values the
 * dashboard knows, so a link to an item without rows keeps its choice (spec 620, FR-007). An unknown
 * value is not an option, and the table drops it (UX-FILTER-01). Roadmap IDs first, then `#N`.
 */
export function ownerOptions(rows: readonly string[], chosen: readonly string[], known: ReadonlySet<string>): { value: string; label: string }[] {
  const values = new Set(rows.filter(Boolean));
  for (const value of chosen) if (known.has(value)) values.add(value);
  return [...values]
    .sort((a, b) => Number(a.startsWith("#")) - Number(b.startsWith("#")) || byLabel.compare(a, b))
    .map((value) => ({ value, label: value }));
}

/** The open pull requests an item owns (its own and those of the issues under it). */
export function openPullRequestsOf(dashboard: Dashboard, item: string): PullRequest[] {
  return dashboard.github.pull_requests.filter((pr) => ownerValues(ownerOf(dashboard, pr.issue)).item === item);
}
