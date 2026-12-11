import { useMemo } from "react";
import { z } from "zod";
import { type DataColumn, type TableSearch, textColumn } from "@/components/blocks/data-table";
import type { Dashboard } from "@/domain/dashboard";
import { knownOwnerValues, type Owner, ownerOf, ownerOptions, ownerValues } from "@/domain/owner";
import { OwnerCell } from "@/lib/owner-view";
import { useText } from "@/lib/text";

// The item and the epic of a pull request on Work and Delivery (spec 620): two columns, each with its
// link to the GitHub issue (./owner-view.tsx) and its faceted filter in the URL.

export const OWNER_FILTERS = ["item", "epic"] as const;
export type OwnerFilter = (typeof OWNER_FILTERS)[number];

/** The fields a table row needs for the two columns: the owner, and its filter values ("" without one). */
export interface OwnerFields {
  owner: Owner;
  item: string;
  epic: string;
}

export function ownerFields(dashboard: Dashboard, issue: number | null): OwnerFields {
  const owner = ownerOf(dashboard, issue);
  return { owner, ...ownerValues(owner) };
}

/**
 * The table's URL state that also takes one value for `item` and `epic` (`?item=US-18`, a link
 * written by hand), as the router itself writes `?item=["US-18"]` (spec 620 research R5).
 */
export function acceptSingleValues<TFilter extends string>(search: TableSearch<TFilter>): TableSearch<TFilter> {
  const single = (raw: unknown) => {
    if (typeof raw !== "object" || raw === null) return raw;
    const copy: Record<string, unknown> = { ...(raw as Record<string, unknown>) };
    for (const name of OWNER_FILTERS) if (typeof copy[name] === "string") copy[name] = [copy[name]];
    return copy;
  };
  return { ...search, schema: z.preprocess(single, search.schema) as unknown as TableSearch<TFilter>["schema"] };
}

/** The columns Item and Epic of a table whose rows carry `OwnerFields`. */
export function useOwnerColumns<TRow extends OwnerFields>(dashboard: Dashboard): DataColumn<TRow>[] {
  const t = useText();
  return useMemo(
    () =>
      OWNER_FILTERS.map(
        (part) =>
          ({
            ...textColumn<TRow>(part as Extract<keyof TRow, string>, t.owner[part], { variant: "mono" }),
            cell: ({ row }: { row: { original: TRow } }) => <OwnerCell dashboard={dashboard} owner={row.original.owner} part={part} />,
          }) as DataColumn<TRow>,
      ),
    [dashboard, t],
  );
}

/** The filters Item and Epic: the rows' values with the chosen values the dashboard knows (spec 620, FR-007). */
export function useOwnerFilters(
  dashboard: Dashboard,
  rows: readonly OwnerFields[],
  chosen: Record<OwnerFilter, readonly string[]>,
): Record<OwnerFilter, { title: string; options: { value: string; label: string }[] }> {
  const t = useText();
  const known = useMemo(() => knownOwnerValues(dashboard), [dashboard]);
  const items = useMemo(() => ownerOptions(rows.map((row) => row.item), chosen.item, known), [rows, chosen.item, known]);
  const epics = useMemo(() => ownerOptions(rows.map((row) => row.epic), chosen.epic, known), [rows, chosen.epic, known]);
  return useMemo(() => ({ item: { title: t.owner.item, options: items }, epic: { title: t.owner.epic, options: epics } }), [t, items, epics]);
}
