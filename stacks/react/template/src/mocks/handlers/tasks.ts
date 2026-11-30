import { HttpResponse, http } from "msw";
import { NewTaskSchema, type Task } from "@/domain/task";

// In-memory data of the prototype; reset by `resetTasks()` in tests.
const seed: Task[] = [
  { id: "1", title: "Read the source materials", done: true },
  { id: "2", title: "Sketch the first screen", done: false },
];
let tasks: Task[] = [...seed];

export function resetTasks(): void {
  tasks = [...seed];
}

export const taskHandlers = [
  http.get("/api/tasks", () => HttpResponse.json(tasks)),
  http.post("/api/tasks", async ({ request }) => {
    const parsed = NewTaskSchema.safeParse(await request.json());
    if (!parsed.success) {
      return HttpResponse.json({ errors: parsed.error.issues }, { status: 400 });
    }
    const task: Task = { id: crypto.randomUUID(), title: parsed.data.title, done: false };
    tasks = [...tasks, task];
    return HttpResponse.json(task, { status: 201 });
  }),
];
