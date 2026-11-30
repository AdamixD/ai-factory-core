import { z } from "zod";

// US-02: a raw material of the supplier catalogue (SRC-03@v1).
export const RawMaterialSchema = z.object({
  id: z.string().uuid(),
  inciName: z.string().min(1).max(100),
  function: z.string(),
  maxConcentration: z.number().min(0).max(100).multipleOf(0.01),
});

export const RawMaterialListSchema = z.array(RawMaterialSchema);

export type RawMaterial = z.infer<typeof RawMaterialSchema>;
