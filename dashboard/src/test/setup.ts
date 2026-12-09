import "@testing-library/jest-dom/vitest";
import { cleanup } from "@testing-library/react";
import { afterEach } from "vitest";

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

// Unit tests never reach the network: a test that needs an answer passes its own fetcher or
// live source (src/api/live.ts, US-41).
if (typeof globalThis.fetch === "function") {
  globalThis.fetch = (input: RequestInfo | URL) => Promise.reject(new TypeError(`no network in unit tests: ${String(input)}`));
}

afterEach(() => {
  cleanup();
  if (typeof window !== "undefined") window.localStorage.clear();
});
