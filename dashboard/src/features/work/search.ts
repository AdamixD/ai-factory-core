import { tableSearch } from "@/components/blocks/data-table";
import { acceptSingleValues } from "@/lib/owner";

/** The URL state of the pull request table (src/app/routes.tsx validates it); `item` and `epic` take one value too (spec 620). */
export const workSearch = acceptSingleValues(tableSearch({ filters: ["checks", "item", "epic"] }));
