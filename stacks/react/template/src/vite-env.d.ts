/// <reference types="vite/client" />

interface ImportMetaEnv {
  readonly VITE_API_MOCKING?: "enabled" | "disabled";
  /** The API's origin when it differs from the app's; empty (the default) means the same origin. */
  readonly VITE_API_BASE_URL?: string;
}
