import "@testing-library/jest-dom/vitest";
import { cleanup } from "@testing-library/react";
import { afterAll, afterEach, beforeAll } from "vitest";
import { resetActivity } from "@/mocks/handlers/activity";
import { resetSettings } from "@/mocks/handlers/settings";
import { resetTasks } from "@/mocks/handlers/tasks";
import { server } from "@/mocks/node";

// jsdom has no media queries; the app shell asks whether the screen is narrow.
if (typeof window !== "undefined" && !window.matchMedia) {
  window.matchMedia = (query: string) =>
    ({
      matches: false,
      media: query,
      onchange: null,
      addEventListener: () => undefined,
      removeEventListener: () => undefined,
      addListener: () => undefined,
      removeListener: () => undefined,
      dispatchEvent: () => false,
    }) as MediaQueryList;
}

beforeAll(() => server.listen({ onUnhandledFrame: "error" }));
afterEach(() => {
  cleanup();
  server.resetHandlers();
  resetTasks();
  resetActivity();
  resetSettings();
});
afterAll(() => server.close());
