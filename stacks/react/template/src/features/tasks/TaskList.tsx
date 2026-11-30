import type { Task } from "@/domain/task";

export function TaskList({ tasks }: { tasks: Task[] }) {
  if (tasks.length === 0) {
    return <p className="text-muted-foreground">No tasks yet.</p>;
  }
  return (
    <ul aria-label="Tasks" className="divide-y divide-border">
      {tasks.map((task) => (
        <li key={task.id} className="flex items-center justify-between gap-4 py-2">
          <span>{task.title}</span>
          <span className="text-label text-muted-foreground">{task.done ? "Done" : "Open"}</span>
        </li>
      ))}
    </ul>
  );
}
