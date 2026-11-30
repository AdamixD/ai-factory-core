import { ModeToggle } from "@/components/ui/mode-toggle";
import { ThemeProvider } from "@/components/ui/theme-provider";
import { Toaster } from "@/components/ui/toast";
import { TooltipProvider } from "@/components/ui/tooltip";
import { TasksPage } from "@/features/tasks/TasksPage";

// Composition only: the app shell wires features together and owns routing when the
// product needs it. Features never import from `app/`. The providers of the UI
// catalogue (colour mode, tooltips, toasts) live here, once.
export function App() {
  return (
    <ThemeProvider>
      <TooltipProvider>
        <Toaster>
          <div className="flex min-h-svh flex-col bg-background text-foreground">
            <header className="flex h-12 shrink-0 items-center justify-between border-b px-6">
              <span className="font-semibold">Product</span>
              <ModeToggle />
            </header>
            <main className="flex flex-1 items-start justify-center p-6">
              <TasksPage />
            </main>
          </div>
        </Toaster>
      </TooltipProvider>
    </ThemeProvider>
  );
}
