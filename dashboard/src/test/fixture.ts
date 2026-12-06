import type { Dashboard } from "@/domain/dashboard";
import document from "./dashboard.fixture.json";

// A dashboard.json built by scripts/factory_dashboard.py on a synthetic repository, its requirement
// IDs moved to FR-90, FR-91 and NFR-90 so they never name core's own (deprecated) rows (local mode, a
// feature branch at the step `implement`, four open pull requests with three collisions). The
// contract test validates it against dashboard/dashboard.schema.json.

/** A fresh copy of the fixture, optionally changed. */
export function fixture(change?: (dashboard: Dashboard) => void): Dashboard {
  const copy = structuredClone(document) as unknown as Dashboard;
  change?.(copy);
  return copy;
}
