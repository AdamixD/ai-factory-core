import { TasksPage } from "@/features/tasks/TasksPage";

// Composition only: the app shell wires features together and owns routing
// when the product needs it. Features never import from `app/`.
export function App() {
  return (
    <main className="flex min-h-screen justify-center bg-background p-lg text-foreground">
      <TasksPage />
    </main>
  );
}
