import { z } from "zod";
import type { UrlSearch } from "@/components/blocks/navigation";

export const HORIZONS = ["Now", "Next", "Later", "Done"] as const;

/** The URL state of the plan (src/app/routes.tsx validates it): the horizon shown, Now by default. */
export const planSearch: UrlSearch<{ horizon: (typeof HORIZONS)[number] }> = {
  schema: z.object({ horizon: z.enum(HORIZONS).catch("Now") }),
  defaults: { horizon: "Now" },
};
