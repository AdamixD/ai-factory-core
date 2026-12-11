import { type Dashboard, githubUrl, LIFECYCLE, type Relation, type RelationKind } from "@/domain/dashboard";
import type { Text } from "@/lib/text";

// The rules of the Relations column and the status filters of the registers (spec 576, research R6
// and R7). The contract computes the relations (ADR-0097); these only decide where a relation links
// and in which order a filter lists the statuses.

/** The kinds shown with a label before their target: the keys of the texts' `registers.relations` (one list,
 * checked against the contract's kinds); the others are an ID or `#N` that speaks for itself. */
type Labels = Text["registers"]["relations"];
type Kinds<T extends RelationKind> = T;
export type LabelledKind = Kinds<Extract<keyof Labels, string>>;

/** The label of a relation's kind in the given texts, or null for a kind shown by its target alone. */
export function relationLabel(kind: RelationKind, labels: Labels): string | null {
  return Object.hasOwn(labels, kind) ? labels[kind as LabelledKind] : null;
}

const GRAPH: ReadonlySet<RelationKind> = new Set<RelationKind>(["replaced-by", "replaces", "change", "requirement", "item"]);
const ADR: ReadonlySet<RelationKind> = new Set<RelationKind>(["adr", "supersedes", "superseded-by", "refines", "refined-by"]);

/** Where a relation leads: a node of the graph, a page on GitHub (null without the repository's URL), or nowhere. */
export type RelationLink = { to: "graph"; node: string } | { to: "github"; href: string | null } | { to: "none" };

export function relationLink(relation: Relation, dashboard: Dashboard): RelationLink {
  const { kind, target } = relation;
  if (!target) return { to: "none" };
  if (GRAPH.has(kind)) return { to: "graph", node: target };
  if (ADR.has(kind)) {
    const adr = dashboard.adrs.find((row) => row.id === target);
    return { to: "github", href: adr ? githubUrl(dashboard, "blob", adr.path) : null };
  }
  if (kind === "issue") return { to: "github", href: githubUrl(dashboard, "issues", target.replace(/^#/, "")) };
  return { to: "none" };
}

/** The distinct statuses present, in lifecycle order; a word outside the lifecycle after them, alphabetically. */
export function statusOptions(statuses: readonly string[]): string[] {
  const rank = (status: string) => {
    const index = (LIFECYCLE as readonly string[]).indexOf(status);
    return index === -1 ? LIFECYCLE.length : index;
  };
  return [...new Set(statuses.filter(Boolean))].sort((a, b) => rank(a) - rank(b) || a.localeCompare(b, "en"));
}
