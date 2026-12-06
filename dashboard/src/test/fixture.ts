import type { Dashboard } from "@/domain/dashboard";
import document from "./dashboard.fixture.json";

// A dashboard.json built by scripts/factory_dashboard.py on the synthetic repository of
// scripts/tests/test_factory_dashboard.py (FixtureTest: local mode, a feature branch at the step
// `implement`, four open pull requests with three collisions; requirement IDs FR-90, FR-91 and NFR-90
// so they never name core's own rows). That test fails when this file drifts (fixed commit dates make it byte-stable);
// regenerate it with
//   DASHBOARD_FIXTURE_UPDATE=1 python3 -m unittest discover -s scripts/tests -p 'test_factory_dashboard.py'
// The contract test validates it against dashboard/dashboard.schema.json.

/** A fresh copy of the fixture, optionally changed. */
export function fixture(change?: (dashboard: Dashboard) => void): Dashboard {
  const copy = structuredClone(document) as unknown as Dashboard;
  change?.(copy);
  return copy;
}
