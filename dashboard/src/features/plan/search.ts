import { z } from "zod";
import type { UrlSearch } from "@/components/blocks/navigation";
import { type Horizon, HORIZONS } from "@/domain/dashboard";

/** The URL state of the plan (src/app/routes.tsx validates it): the horizon shown, Now by default. */
export const planSearch: UrlSearch<{ horizon: Horizon }> = {
  schema: z.object({ horizon: z.enum(HORIZONS).catch("Now") }),
  defaults: { horizon: "Now" },
};
