import { HttpResponse, http } from "msw";
import type { RawMaterial } from "@/domain/raw-material";

// Rows of SRC-03@v1 (raw materials and limits).
export const rawMaterials: RawMaterial[] = [
  { id: "0b6f8c1e-0001-4000-8000-000000000001", inciName: "Aqua", function: "solvent", maxConcentration: 100 },
  { id: "0b6f8c1e-0001-4000-8000-000000000002", inciName: "Glycerin", function: "humectant", maxConcentration: 10 },
  { id: "0b6f8c1e-0001-4000-8000-000000000003", inciName: "Cetearyl Alcohol", function: "emulsifier", maxConcentration: 8 },
  { id: "0b6f8c1e-0001-4000-8000-000000000004", inciName: "Phenoxyethanol", function: "preservative", maxConcentration: 1 },
  { id: "0b6f8c1e-0001-4000-8000-000000000005", inciName: "Tocopherol", function: "antioxidant", maxConcentration: 0.5 },
];

export const rawMaterialHandlers = [http.get("/api/raw-materials", () => HttpResponse.json(rawMaterials))];
