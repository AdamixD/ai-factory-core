import { z } from "zod";
import { OWNERS } from "./task";

// Activity log of the reference application: the server-mode data table reads it one page at a
// time from the API.

export const ACTIVITY_ACTIONS = ["created", "updated", "completed", "commented", "assigned"] as const;

export const ActivitySchema = z.object({
  id: z.string().min(1),
  /** ISO date and time. */
  at: z.iso.datetime(),
  actor: z.enum(OWNERS),
  action: z.enum(ACTIVITY_ACTIONS),
  task: z.string(),
  summary: z.string(),
});

export const ActivityPageSchema = z.object({ rows: z.array(ActivitySchema), total: z.number().int().min(0) });

export type Activity = z.infer<typeof ActivitySchema>;
export type ActivityAction = z.infer<typeof ActivitySchema>["action"];
