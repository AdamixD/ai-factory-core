// The time every end-to-end test starts at (ai-factory-core #146): e2e/state.ts fixes the clock of
// every page at it, so dates on a screen are the same in every run. This file belongs to the
// product: set the time after the last event of the product's sample data (src/mocks/data/), so
// an action taken in a test is dated after the records it acts on. Write it in ISO 8601 with Z or
// an offset (`2026-12-15T09:00:00Z`); any other value stops the run. A test that needs another
// moment, such as an expiry, moves its page clock itself (page.clock.setFixedTime).

/** The fixed time of every end-to-end test. */
export const FIXED_TIME = "2026-01-15T09:00:00Z";
