import { delay, HttpResponse, type JsonBodyType } from "msw";

// Test scenarios of the mocks: an end-to-end test that needs a page in a state the seed data
// never produces (loading, failed, empty) stores `{"<endpoint>": "<scenario>"}` as JSON under
// `mock-scenario` in sessionStorage before the page loads (see e2e/scenario.ts). Without the
// key, every endpoint answers from its data. The handlers run in the page, so they read it there.

export type Scenario = "loading" | "error" | "empty";

const KEY = "mock-scenario";

function scenarioOf(endpoint: string): Scenario | undefined {
  if (typeof sessionStorage === "undefined") return undefined;
  const stored = sessionStorage.getItem(KEY);
  return stored ? (JSON.parse(stored) as Partial<Record<string, Scenario>>)[endpoint] : undefined;
}

/**
 * The response of a scenario for this endpoint, or undefined to answer from the data:
 * "loading" never answers, "error" answers 503, "empty" answers `empty`.
 */
export async function scenarioResponse(endpoint: string, empty: JsonBodyType): Promise<Response | undefined> {
  switch (scenarioOf(endpoint)) {
    case "loading":
      await delay("infinite");
      return undefined;
    case "error":
      return HttpResponse.json({ message: `The ${endpoint} service did not respond` }, { status: 503 });
    case "empty":
      return HttpResponse.json(empty);
    default:
      return undefined;
  }
}
