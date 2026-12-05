import { tableSearch } from "@/components/blocks/data-table";

/** The URL state of the tasks list (src/app/routes.tsx validates it; the table reads it). */
export const tasksSearch = tableSearch({ filters: ["status", "owner", "priority"] });
