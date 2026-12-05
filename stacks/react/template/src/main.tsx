import { bootstrap } from "@/app/bootstrap";
import "@/styles/globals.css";

// The prototype runs on mocks (MSW) until the product has a backend; set
// VITE_API_MOCKING=disabled to call a real API.
async function startMocking(): Promise<void> {
  if (import.meta.env.VITE_API_MOCKING === "disabled") return;
  const { worker } = await import("@/mocks/browser");
  await worker.start({ onUnhandledFrame: "bypass", quiet: true });
}

const container = document.getElementById("root");
if (!container) throw new Error("index.html has no #root element");

await bootstrap(container, startMocking);
