import { HttpResponse, http } from "msw";
import { z } from "zod";
import { NewTaskSchema, type Task, TaskStatusSchema } from "@/domain/task";
import { seedTasks } from "../data/seed";
import { scenarioResponse } from "../scenario";

// In-memory tasks of the prototype; reset by `resetTasks()` in tests.
let tasks: Task[] = seedTasks();

export function resetTasks(): void {
  tasks = seedTasks();
}

const Ids = z.object({ ids: z.array(z.string()).min(1) });

export const taskHandlers = [
  http.get("/api/tasks", async () => (await scenarioResponse("tasks", [])) ?? HttpResponse.json(tasks)),
  http.post("/api/tasks", async ({ request }) => {
    const parsed = NewTaskSchema.safeParse(await request.json());
    if (!parsed.success) {
      return HttpResponse.json({ errors: parsed.error.issues }, { status: 400 });
    }
    if (tasks.some((task) => task.title.toLowerCase() === parsed.data.title.toLowerCase())) {
      return HttpResponse.json({ field: "title", message: "A task with this title already exists" }, { status: 409 });
    }
    const number = Math.max(1000, ...tasks.map((task) => Number(task.code.slice(4)))) + 1;
    const task: Task = { id: crypto.randomUUID(), code: `TSK-${number}`, status: "todo", ...parsed.data };
    tasks = [task, ...tasks];
    return HttpResponse.json(task, { status: 201 });
  }),
  http.post("/api/tasks/status", async ({ request }) => {
    const parsed = Ids.extend({ status: TaskStatusSchema }).safeParse(await request.json());
    if (!parsed.success) return HttpResponse.json({ errors: parsed.error.issues }, { status: 400 });
    const ids = new Set(parsed.data.ids);
    tasks = tasks.map((task) => (ids.has(task.id) ? { ...task, status: parsed.data.status } : task));
    return HttpResponse.json({ updated: ids.size });
  }),
  http.post("/api/tasks/delete", async ({ request }) => {
    const parsed = Ids.safeParse(await request.json());
    if (!parsed.success) return HttpResponse.json({ errors: parsed.error.issues }, { status: 400 });
    const ids = new Set(parsed.data.ids);
    tasks = tasks.filter((task) => !ids.has(task.id));
    return HttpResponse.json({ deleted: ids.size });
  }),
];
