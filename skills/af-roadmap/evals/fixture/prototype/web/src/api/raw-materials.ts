import { ApiError } from "@/api/tasks";
import { type RawMaterial, RawMaterialListSchema } from "@/domain/raw-material";

export async function listRawMaterials(): Promise<RawMaterial[]> {
  const response = await fetch("/api/raw-materials");
  if (!response.ok) {
    throw new ApiError(response.status, `GET /api/raw-materials failed with ${response.status}`);
  }
  return RawMaterialListSchema.parse(await response.json());
}
