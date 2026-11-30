import { z } from "zod";

// Domain schemas are the single source of truth for the shape of data in the
// prototype: the API client, the mocks and the tests all parse with them.
export const TaskSchema = z.object({
  id: z.string().min(1),
  title: z.string().trim().min(1, "Enter a title").max(120, "Use at most 120 characters"),
  done: z.boolean(),
});

export const NewTaskSchema = TaskSchema.pick({ title: true });
export const TaskListSchema = z.array(TaskSchema);

export type Task = z.infer<typeof TaskSchema>;
export type NewTask = z.infer<typeof NewTaskSchema>;
