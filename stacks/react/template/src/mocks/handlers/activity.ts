import { HttpResponse, http } from "msw";
import type { Activity } from "@/domain/activity";
import { seedActivity, seedTasks } from "../data/seed";
import { scenarioResponse } from "../scenario";

// A paginated list endpoint (server mode of the data table): search, filters, sorting and paging
// happen on the "server". `failNextActivity()` makes the next request fail (error state tests);
// end-to-end tests use the scenarios of ../scenario.
const entries: Activity[] = seedActivity(seedTasks());
let fail = false;

export function failNextActivity(): void {
  fail = true;
}

export function resetActivity(): void {
  fail = false;
}

export const activityHandlers = [
  http.get("/api/activity", async ({ request }) => {
    const response = await scenarioResponse("activity", { rows: [], total: 0 });
    if (response) return response;
    if (fail) {
      fail = false;
      return HttpResponse.json({ message: "The activity service did not respond" }, { status: 503 });
    }
    const url = new URL(request.url);
    const q = (url.searchParams.get("q") ?? "").toLowerCase();
    const actions = url.searchParams.get("action")?.split(",").filter(Boolean) ?? [];
    const sort = url.searchParams.get("sort") ?? "-at";
    const page = Math.max(1, Number(url.searchParams.get("page") ?? 1));
    const size = Math.min(100, Math.max(1, Number(url.searchParams.get("size") ?? 25)));
    let rows = entries.filter(
      (entry) =>
        (!q || `${entry.summary} ${entry.task} ${entry.actor}`.toLowerCase().includes(q)) &&
        (!actions.length || actions.includes(entry.action)),
    );
    const key = sort.replace(/^-/, "") as keyof Activity;
    const direction = sort.startsWith("-") ? -1 : 1;
    if (key in (entries[0] ?? {})) {
      rows = [...rows].sort((a, b) => String(a[key]).localeCompare(String(b[key])) * direction);
    }
    return HttpResponse.json({ rows: rows.slice((page - 1) * size, page * size), total: rows.length });
  }),
];
