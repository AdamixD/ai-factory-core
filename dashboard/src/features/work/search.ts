import { tableSearch } from "@/components/blocks/data-table";

/** The URL state of the pull request table (src/app/routes.tsx validates it). */
export const workSearch = tableSearch({ filters: ["checks"] });
