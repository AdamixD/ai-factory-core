import { z } from "zod";
import { tableSearch, type TableUrlState } from "@/components/blocks/data-table";
import type { UrlSearch } from "@/components/blocks/navigation";
import { WINDOW_IDS, type WindowId } from "@/domain/dashboard";

/** The window of the Delivery page; since the latest release by default (spec 237). */
export const windowSearch: UrlSearch<{ window: WindowId }> = {
  schema: z.object({ window: z.enum(WINDOW_IDS).catch("release") }),
  defaults: { window: "release" },
};

/** The table of the window's merged pull requests. */
export const mergedSearch = tableSearch();

/** The whole URL state of the Delivery page (src/app/routes.tsx validates it): the window and the table. */
export const deliverySearch: UrlSearch<TableUrlState<never> & { window: WindowId }> = {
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
