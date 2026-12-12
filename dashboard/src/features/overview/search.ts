import { z } from "zod";
import { tableSearch } from "@/components/blocks/data-table";
import type { UrlSearch } from "@/components/blocks/navigation";
import { EPIC_GROUPS, type EpicGroup } from "@/domain/board";

/** The URL state of the release table on Overview (spec 575). */
export const overviewSearch = tableSearch({ filters: ["type"] });

/** The epic-state filter of Overview's epics panel (spec 687 FR-009): in progress by default. */
export const epicsSearch: UrlSearch<{ epics: EpicGroup }> = {
  schema: z.object({ epics: z.enum(EPIC_GROUPS).catch("in-progress") }),
  defaults: { epics: "in-progress" },
};

type OverviewState = z.infer<typeof overviewSearch.schema> & { epics: EpicGroup };

/** Both of Overview's URL states, as the route validates them (src/app/routes.tsx). */
export const overviewRouteSearch: UrlSearch<OverviewState> = {
  schema: z
    .record(z.string(), z.unknown())
    .catch({})
    .transform((raw): OverviewState => ({ ...overviewSearch.schema.parse(raw), ...epicsSearch.schema.parse(raw) })) as unknown as z.ZodType<OverviewState>,
  defaults: { ...overviewSearch.defaults, ...epicsSearch.defaults },
};
