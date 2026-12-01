import { tableSearch } from "@/components/blocks/data-table";

/** The URL state of the activity log (newest first by default). */
export const activitySearch = tableSearch({ filters: ["action"], sort: "-at" });
