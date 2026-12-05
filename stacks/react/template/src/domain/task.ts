import { z } from "zod";

// Domain schemas are the single source of truth for the shape of data in the
// prototype: the API client, the mocks and the tests all parse with them.

export const TASK_STATUSES = ["todo", "in_progress", "review", "done"] as const;
export const TASK_PRIORITIES = ["low", "medium", "high"] as const;
export const OWNERS = ["Anna Nowak", "Piotr Zieliński", "Ewa Wiśniewska", "Marek Kowalski", "Julia Lewandowska", "Tomasz Wójcik"] as const;

export const TaskStatusSchema = z.enum(TASK_STATUSES);
export const TaskPrioritySchema = z.enum(TASK_PRIORITIES);

export const TaskSchema = z.object({
  id: z.string().min(1),
  code: z.string().regex(/^TSK-\d{4}$/),
  title: z.string().trim().min(1, "Enter a title").max(120, "Use at most 120 characters"),
  status: TaskStatusSchema,
  owner: z.enum(OWNERS),
  priority: TaskPrioritySchema,
  /** ISO date (YYYY-MM-DD). */
  due: z.iso.date(),
  /** Estimate in hours. */
  estimate: z.number().int().min(1).max(80),
});

export const TaskListSchema = z.array(TaskSchema);

/** What the "New task" form sends; the server assigns the id, code and status. */
export const NewTaskSchema = TaskSchema.pick({ title: true, owner: true, priority: true, due: true, estimate: true });

export type Task = z.infer<typeof TaskSchema>;
export type TaskStatus = z.infer<typeof TaskStatusSchema>;
export type TaskPriority = z.infer<typeof TaskPrioritySchema>;
export type NewTask = z.infer<typeof NewTaskSchema>;
