import type { TablePage, TableQuery } from "@/components/blocks/data-table";
import { type Activity, ActivityPageSchema } from "@/domain/activity";
import { request } from "./client";

/** One page of the activity log for the data table's query (server mode). */
export async function listActivity(query: TableQuery): Promise<TablePage<Activity>> {
  const params = new URLSearchParams({ page: String(query.page), size: String(query.size) });
  if (query.q) params.set("q", query.q);
  if (query.sort) params.set("sort", `${query.sort.desc ? "-" : ""}${query.sort.id}`);
  for (const [name, values] of Object.entries(query.filters)) {
    if (values.length) params.set(name, values.join(","));
  }
  return ActivityPageSchema.parse(await request(`/api/activity?${params.toString()}`));
}
