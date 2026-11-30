import { HttpResponse, http } from "msw";
import { type Formula, FormulaSchema } from "@/domain/formula";
import { rawMaterials } from "./raw-materials";

const [aqua, glycerin, cetearyl, phenoxy] = rawMaterials;

const seed: Formula[] = [
  {
    id: "7c1d2e3f-0002-4000-8000-000000000001",
    name: "Hand cream",
    status: "draft",
    phases: [
      { name: "Water phase", lines: [{ rawMaterialId: aqua?.id ?? "", share: 85.5 }, { rawMaterialId: glycerin?.id ?? "", share: 5 }] },
      { name: "Oil phase", lines: [{ rawMaterialId: cetearyl?.id ?? "", share: 8.75 }] },
      { name: "Cool-down phase", lines: [{ rawMaterialId: phenoxy?.id ?? "", share: 0.75 }] },
    ],
  },
];
let formulas: Formula[] = [...seed];

export function resetFormulas(): void {
  formulas = [...seed];
}

function total(formula: Formula): number {
  return formula.phases.flatMap((phase) => phase.lines).reduce((sum, line) => sum + line.share, 0);
}

export const formulaHandlers = [
  http.get("/api/formulas", () => HttpResponse.json(formulas)),
  http.put("/api/formulas/:id", async ({ request, params }) => {
    const parsed = FormulaSchema.safeParse(await request.json());
    if (!parsed.success) {
      return HttpResponse.json({ errors: parsed.error.issues }, { status: 400 });
    }
    const current = formulas.find((formula) => formula.id === params.id);
    if (current?.status === "approved") {
      return HttpResponse.json({ title: "An approved formula is read-only" }, { status: 409 });
    }
    if (Math.abs(total(parsed.data) - 100) > 0.0005) {
      return HttpResponse.json({ title: "Shares must sum to 100.000 %" }, { status: 422 });
    }
    formulas = [...formulas.filter((formula) => formula.id !== params.id), parsed.data];
    return HttpResponse.json(parsed.data);
  }),
  http.post("/api/formulas/:id/approval", ({ params }) => {
    const current = formulas.find((formula) => formula.id === params.id);
    if (!current) {
      return HttpResponse.json({ title: "Formula not found" }, { status: 404 });
    }
    const approved: Formula = { ...current, status: "approved" };
    formulas = formulas.map((formula) => (formula.id === approved.id ? approved : formula));
    return HttpResponse.json(approved);
  }),
];
