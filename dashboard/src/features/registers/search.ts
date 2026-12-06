import { tableSearch } from "@/components/blocks/data-table";

// The URL state of the register tables (src/app/routes.tsx validates it).
export const requirementsSearch = tableSearch({ filters: ["kind", "status"] });
export const decisionsSearch = tableSearch({ filters: ["status"] });
export const changesSearch = tableSearch({ filters: ["status"] });
export const findingsSearch = tableSearch();
