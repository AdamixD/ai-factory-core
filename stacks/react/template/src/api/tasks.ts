import { type NewTask, type Task, TaskListSchema, TaskSchema } from "@/domain/task";

// Shared API client: every response is parsed with the domain schema, so a
// mismatch between the mock (or later the server) and the domain fails loudly.
export class ApiError extends Error {
  constructor(
    readonly status: number,
    message: string,
  ) {
    super(message);
    this.name = "ApiError";
  }
}

async function request(path: string, init?: RequestInit): Promise<unknown> {
  const response = await fetch(path, {
    ...init,
    headers: { "Content-Type": "application/json", ...init?.headers },
  });
  if (!response.ok) {
    throw new ApiError(response.status, `${init?.method ?? "GET"} ${path} failed with ${response.status}`);
  }
  return response.json();
}

export async function listTasks(): Promise<Task[]> {
  return TaskListSchema.parse(await request("/api/tasks"));
}

export async function createTask(input: NewTask): Promise<Task> {
  return TaskSchema.parse(await request("/api/tasks", { method: "POST", body: JSON.stringify(input) }));
}
