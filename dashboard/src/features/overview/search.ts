import { tableSearch } from "@/components/blocks/data-table";

/** The URL state of the release table on Overview (src/app/routes.tsx validates it; spec 575). */
export const overviewSearch = tableSearch({ filters: ["type"] });
