import { z } from "zod";

// US-03, US-04: a formula with phases and lines; shares in % w/w with three
// decimal places (FR-03); approval makes it read-only (FR-05).
export const FormulaLineSchema = z.object({
  rawMaterialId: z.string().uuid(),
  share: z.number().gt(0).max(100).multipleOf(0.001),
});

export const PhaseSchema = z.object({
  name: z.string().trim().min(1).max(60),
  lines: z.array(FormulaLineSchema).min(1),
});

export const FormulaStatusSchema = z.enum(["draft", "approved"]);

export const FormulaSchema = z.object({
  id: z.string().uuid(),
  name: z.string().trim().min(1).max(120),
  status: FormulaStatusSchema,
  phases: z.array(PhaseSchema).min(1),
});

export const FormulaListSchema = z.array(FormulaSchema);

export type Formula = z.infer<typeof FormulaSchema>;
export type FormulaStatus = z.infer<typeof FormulaStatusSchema>;
