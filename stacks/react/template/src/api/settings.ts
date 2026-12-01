import { type Settings, SettingsSchema } from "@/domain/settings";
import { request } from "./client";

export async function getSettings(): Promise<Settings> {
  return SettingsSchema.parse(await request("/api/settings"));
}

export async function saveSettings(settings: Settings): Promise<Settings> {
  return SettingsSchema.parse(await request("/api/settings", { method: "PUT", body: JSON.stringify(settings) }));
}
