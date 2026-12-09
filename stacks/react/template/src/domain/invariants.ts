import type { z } from "zod";

// The invariant registry (ai-factory-core FR-29, ADR-0016): each vector file of the product's
// tests/vectors/ by its invariant name, mapped to the check that runs its cases. The runner
// (src/domain/invariants.test.ts) fails on a vector file without an entry and on an entry
// without a file. An entry only wraps the domain export the app itself uses (a schema with
// zodCheck, or a function) and translates its outcome into an error code; the rule itself never
// lives here. A backend mirrors this registry in its own language.
//
//   export const invariants: Record<string, Check> = {
//     quantity: zodCheck(QuantitySchema, { too_small: "quantity-not-positive", invalid_type: "quantity-not-whole" }),
//   };

export type CheckResult = { valid: true } | { valid: false; errorCode: string };
export type Check = (input: unknown) => CheckResult;

/** Error codes by Zod issue code (`too_small`, `too_big`, `invalid_format`, `invalid_type`, …). */
export type IssueCodes = Partial<Record<z.core.$ZodIssue["code"], string>>;

/**
 * Check an input with a domain schema. The first issue becomes the error code: a `refine` names
 * its own code with `params: { code }`, any other issue takes the code mapped from its Zod issue
 * code. An issue without a code throws, so a vector never passes by accident.
 */
export function zodCheck(schema: z.ZodType, codes: IssueCodes = {}): Check {
  return (input) => {
    const result = schema.safeParse(input);
    if (result.success) return { valid: true };
    const issue = result.error.issues[0];
    if (!issue) throw new Error("Zod reported a failure without an issue");
    const own: unknown = issue.code === "custom" ? issue.params?.code : undefined;
    const errorCode = typeof own === "string" ? own : codes[issue.code];
    if (!errorCode) {
      throw new Error(
        `No error code for the Zod issue "${issue.code}" at ${JSON.stringify(issue.path)} (${issue.message}): ` +
          "map it in the entry's codes or give the refine params.code",
      );
    }
    return { valid: false, errorCode };
  };
}

export const invariants: Record<string, Check> = {};
