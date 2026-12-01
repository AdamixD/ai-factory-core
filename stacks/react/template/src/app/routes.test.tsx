import { describe, expect, it } from "vitest";
import { Link } from "@/components/blocks/navigation";

// Links are checked against the routes of src/app/routes.tsx (ai-factory-core ADR-0035, spec
// 063 US7/2): `npm run typecheck` fails when the expected error below disappears, that is when
// a link to a route that does not exist would type-check.
describe("typed links", () => {
  it("rejects a link to a route that does not exist", () => {
    // @ts-expect-error "/reports" is not a route of the product
    const broken = <Link to="/reports">Reports</Link>;
    const valid = <Link to="/tasks/new">New task</Link>;
    expect([broken, valid]).toHaveLength(2);
  });
});
