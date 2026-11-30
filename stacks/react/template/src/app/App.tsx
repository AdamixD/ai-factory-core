import { useEffect, useState } from "react";
import { ModeToggle } from "@/components/ui/mode-toggle";
import { ThemeProvider } from "@/components/ui/theme-provider";
import { Toaster } from "@/components/ui/toast";
import { TooltipProvider } from "@/components/ui/tooltip";
import { TasksPage } from "@/features/tasks/TasksPage";
import { CatalogueShowcase } from "./CatalogueShowcase";

function useHash(): string {
  const [hash, setHash] = useState(() => window.location.hash);
  useEffect(() => {
    const update = () => setHash(window.location.hash);
    window.addEventListener("hashchange", update);
    return () => window.removeEventListener("hashchange", update);
  }, []);
  return hash;
}

// Composition only: the app shell wires features together and owns routing when the
// product needs it. Features never import from `app/`. The providers of the UI
// catalogue (colour mode, tooltips, toasts) live here, once; /#catalogue shows the
// catalogue showcase.
export function App() {
  const hash = useHash();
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
              {hash === "#catalogue" ? <CatalogueShowcase /> : <TasksPage />}
            </main>
          </div>
        </Toaster>
      </TooltipProvider>
    </ThemeProvider>
  );
}
