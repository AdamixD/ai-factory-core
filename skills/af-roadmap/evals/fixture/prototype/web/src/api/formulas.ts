import { ApiError } from "@/api/tasks";
import { type Formula, FormulaListSchema, FormulaSchema } from "@/domain/formula";

async function send(path: string, init?: RequestInit): Promise<unknown> {
  const response = await fetch(path, {
    ...init,
    headers: { "Content-Type": "application/json", ...init?.headers },
  });
  if (!response.ok) {
    throw new ApiError(response.status, `${init?.method ?? "GET"} ${path} failed with ${response.status}`);
  }
  return response.json();
}

export async function listFormulas(): Promise<Formula[]> {
  return FormulaListSchema.parse(await send("/api/formulas"));
}

export async function saveFormula(formula: Formula): Promise<Formula> {
  return FormulaSchema.parse(await send(`/api/formulas/${formula.id}`, { method: "PUT", body: JSON.stringify(formula) }));
}

export async function approveFormula(id: string): Promise<Formula> {
  return FormulaSchema.parse(await send(`/api/formulas/${id}/approval`, { method: "POST" }));
}
