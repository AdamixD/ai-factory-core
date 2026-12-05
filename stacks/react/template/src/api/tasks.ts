import { z } from "zod";
import { type NewTask, type Task, TaskListSchema, TaskSchema, type TaskStatus } from "@/domain/task";
import { request } from "./client";

export { ApiError } from "./client";

export async function listTasks(): Promise<Task[]> {
  return TaskListSchema.parse(await request("/api/tasks"));
}

export async function createTask(input: NewTask): Promise<Task> {
  return TaskSchema.parse(await request("/api/tasks", { method: "POST", body: JSON.stringify(input) }));
}

/** Sets the status of several tasks; returns the number of tasks changed. */
export async function setTaskStatus(ids: string[], status: TaskStatus): Promise<number> {
  const body = await request("/api/tasks/status", { method: "POST", body: JSON.stringify({ ids, status }) });
  return z.object({ updated: z.number() }).parse(body).updated;
}

/** Deletes several tasks; returns the number of tasks deleted. */
export async function deleteTasks(ids: string[]): Promise<number> {
  const body = await request("/api/tasks/delete", { method: "POST", body: JSON.stringify({ ids }) });
  return z.object({ deleted: z.number() }).parse(body).deleted;
}

/** The field error of a rejected create (409: a task with this title exists). */
export const TaskConflictSchema = z.object({ field: z.literal("title"), message: z.string() });
