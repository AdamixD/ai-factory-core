import { HttpResponse, http } from "msw";
import { type Settings, SettingsSchema } from "@/domain/settings";
import { defaultSettings } from "../data/seed";
import { scenarioResponse } from "../scenario";

let settings: Settings = { ...defaultSettings };

export function resetSettings(): void {
  settings = { ...defaultSettings };
}

export const settingsHandlers = [
  http.get("/api/settings", async () => (await scenarioResponse("settings", settings)) ?? HttpResponse.json(settings)),
  http.put("/api/settings", async ({ request }) => {
    const parsed = SettingsSchema.safeParse(await request.json());
    if (!parsed.success) return HttpResponse.json({ errors: parsed.error.issues }, { status: 400 });
    settings = parsed.data;
    return HttpResponse.json(settings);
  }),
];
