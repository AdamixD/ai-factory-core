import { StrictMode } from "react";
import { createRoot } from "react-dom/client";
import { App } from "./App";
import { MockingError } from "./MockingError";

// Starts the mocks, then mounts the app. When the mocks fail to start, the page
// says so instead of staying blank.
export async function bootstrap(container: HTMLElement, startMocking: () => Promise<void>): Promise<void> {
  const root = createRoot(container);
  try {
    await startMocking();
  } catch (error) {
    console.error("The mock API did not start", error);
    root.render(<MockingError message={error instanceof Error ? error.message : String(error)} />);
    return;
  }
  root.render(
    <StrictMode>
      <App />
    </StrictMode>,
  );
}
