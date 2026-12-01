import { describe, it } from "vitest";
import { Link } from "@/components/blocks/navigation";

// Links are checked against the routes of src/app/routes.tsx (ai-factory-core ADR-0035, spec
// 063 US7/2). The check is the type check itself: `npm run typecheck` fails when the expected
// error below disappears, that is when a link to a route that does not exist would type-check.
// The test only names the check for the UX standard; it asserts nothing at run time.
describe("typed links", () => {
  it("rejects a link to a route that does not exist", () => {
    // @ts-expect-error "/reports" is not a route of the product
    void (<Link to="/reports">Reports</Link>);
    void (<Link to="/tasks/new">New task</Link>);
  });
});
