import { beforeAll } from "vitest";

/**
 * Delivery is a lazy route (the chart library loads with it, spec 643): a test file that opens it loads the module once
 * before its tests, so a cold import under a loaded test run does not outlast the queries' wait.
 */
export function preloadDelivery(): void {
  beforeAll(() => import("@/features/delivery/DeliveryPage"), 30_000);
}
