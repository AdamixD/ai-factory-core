import { StrictMode } from "react";
import { createRoot } from "react-dom/client";
import { App } from "@/app/App";
import "@/styles/globals.css";

// The prototype runs on mocks (MSW) until the product has a backend; set
// VITE_API_MOCKING=disabled to call a real API.
async function enableMocking(): Promise<void> {
  if (import.meta.env.VITE_API_MOCKING === "disabled") return;
  const { worker } = await import("@/mocks/browser");
  await worker.start({ onUnhandledFrame: "bypass", quiet: true });
}

const root = document.getElementById("root");
if (!root) throw new Error("index.html has no #root element");

await enableMocking();
createRoot(root).render(
  <StrictMode>
    <App />
  </StrictMode>,
);
