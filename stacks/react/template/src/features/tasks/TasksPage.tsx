import { useEffect, useState } from "react";
import { createTask, listTasks } from "@/api/tasks";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import type { NewTask, Task } from "@/domain/task";
import { AddTaskForm } from "./AddTaskForm";
import { TaskList } from "./TaskList";

// Reference slice (ai-factory-core ADR-0024): domain schema -> API client -> mock
// handler -> feature components. Copy this shape for new features; delete the
// slice when the product has its own (see docs/structure.md).
export function TasksPage() {
  const [tasks, setTasks] = useState<Task[] | null>(null);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    listTasks()
      .then(setTasks)
      .catch(() => setError("Tasks could not be loaded."));
  }, []);

  async function add(input: NewTask) {
    const task = await createTask(input);
    setTasks((current) => [...(current ?? []), task]);
  }

  return (
    <Card className="w-full max-w-xl">
      <CardHeader>
        <CardTitle>
          <h1 className="text-heading font-semibold">Tasks</h1>
        </CardTitle>
      </CardHeader>
      <CardContent className="flex flex-col gap-6">
        {error && <p role="alert" className="text-destructive">{error}</p>}
        {tasks === null && !error ? <p className="text-muted-foreground">Loading…</p> : null}
        {tasks && <TaskList tasks={tasks} />}
        <AddTaskForm onAdd={add} />
      </CardContent>
    </Card>
  );
}
