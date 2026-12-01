import { z } from "zod";

// Workspace settings of the reference application (the settings page).

export const DENSITIES = ["comfortable", "compact"] as const;

export const SettingsSchema = z.object({
  workspaceName: z.string().trim().min(1, "Enter the workspace name").max(60, "Use at most 60 characters"),
  contactEmail: z.email("Enter an email address in the correct format, like name@example.com"),
  dailyDigest: z.boolean(),
  notifyOnAssign: z.boolean(),
  density: z.enum(DENSITIES),
});

export type Settings = z.infer<typeof SettingsSchema>;
