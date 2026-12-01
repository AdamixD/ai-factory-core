import { useEffect, useState } from "react";
import { createTask, listTasks } from "@/api/tasks";
import { Card, CardAction, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card";
import { Skeleton } from "@/components/ui/skeleton";
import type { NewTask, Task } from "@/domain/task";
import { AddTaskForm } from "./AddTaskForm";
import { TaskList } from "./TaskList";

// Reference slice (ai-factory-core ADR-0024): domain schema -> API client -> mock
// handler -> feature components composed from the UI catalogue (ADR-0031). Copy this
// shape for new features; delete the slice when the product has its own (see
// docs/structure.md).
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
    <Card className="w-full max-w-2xl">
      <CardHeader>
        <CardTitle>
          <h1 className="text-xl font-semibold">Tasks</h1>
        </CardTitle>
        <CardDescription>Reference slice: replace it with the product's first feature.</CardDescription>
        <CardAction>
          <AddTaskForm onAdd={add} />
        </CardAction>
      </CardHeader>
      <CardContent className="flex flex-col gap-6">
        {error && (
          <p role="alert" className="text-destructive">
            {error}
          </p>
        )}
        {tasks === null && !error ? (
          <div role="status" aria-label="Loading tasks" className="flex flex-col gap-2">
            <Skeleton className="h-4 w-3/4" />
            <Skeleton className="h-4 w-1/2" />
          </div>
        ) : null}
        {tasks && <TaskList tasks={tasks} />}
      </CardContent>
    </Card>
  );
}
