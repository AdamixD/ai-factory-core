import { z } from "zod";
import { tableSearch, type TableUrlState } from "@/components/blocks/data-table";
import type { UrlSearch } from "@/components/blocks/navigation";
import { WINDOW_IDS, type WindowId } from "@/domain/dashboard";
import { acceptSingleValues, type OwnerFilter } from "@/lib/owner";

/** The window in the URL: `release`, `1d`, `7d`, `30d` or `90d` (a bare number would be written as a JSON string). */
export const WINDOW_PARAMS = { release: "release", "1": "1d", "7": "7d", "30": "30d", "90": "90d" } as const satisfies Record<WindowId, string>;
export type WindowParam = (typeof WINDOW_PARAMS)[WindowId];

/** The window of a URL value. */
export function windowId(param: WindowParam): WindowId {
  return WINDOW_IDS.find((id) => WINDOW_PARAMS[id] === param) ?? "release";
}

/** The window of the Delivery page; since the latest release by default (spec 237). */
export const windowSearch: UrlSearch<{ window: WindowParam }> = {
  schema: z.object({ window: z.enum(["release", "1d", "7d", "30d", "90d"]).catch("release") }),
  defaults: { window: "release" },
};

/** The table of the window's merged pull requests, filtered by item and epic (spec 620). */
export const mergedSearch = acceptSingleValues(tableSearch({ filters: ["item", "epic"] }));

/** The whole URL state of the Delivery page (src/app/routes.tsx validates it): the window and the table. */
export const deliverySearch: UrlSearch<TableUrlState<OwnerFilter> & { window: WindowParam }> = {
  schema: z.record(z.string(), z.unknown()).transform((raw) => ({ ...mergedSearch.schema.parse(raw), ...windowSearch.schema.parse(raw) })),
  defaults: { ...mergedSearch.defaults, ...windowSearch.defaults },
};

/** The execution card's URL: one pull request (`pr`) or the pull requests of a roadmap item (`item`). */
export const executionSearch: UrlSearch<{ pr?: number; item?: string }> = {
  schema: z.object({
    pr: z.coerce.number().int().min(1).optional().catch(undefined),
    item: z
      .string()
      .regex(/^(E[1-9]\d*|US-\d{2,}|T-\d{2,})$/)
      .optional()
      .catch(undefined),
  }),
  defaults: {},
};
