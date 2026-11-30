import { TasksPage } from "@/features/tasks/TasksPage";

// Composition only: the app shell wires features together and owns routing
// when the product needs it. Features never import from `app/`.
export function App() {
  return (
    <main className="flex min-h-screen items-start justify-center bg-background p-6 text-foreground">
      <TasksPage />
    </main>
  );
}
