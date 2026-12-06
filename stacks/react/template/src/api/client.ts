// Shared API client: every response is parsed with the domain schema by the calling module, so a
// mismatch between the mock (or later the server) and the domain fails loudly.
export class ApiError extends Error {
  constructor(
    readonly status: number,
    message: string,
    /** The parsed JSON body of the error response, when there is one. */
    readonly body?: unknown,
  ) {
    super(message);
    this.name = "ApiError";
  }
}

// The API's origin when the app is served from another one (VITE_API_BASE_URL at build time);
// empty means the same origin: the dev proxy in development, the mocks in tests.
function baseUrl(): string {
  return import.meta.env.VITE_API_BASE_URL ?? "";
}

export async function request(path: string, init?: RequestInit): Promise<unknown> {
  const response = await fetch(`${baseUrl()}${path}`, {
    ...init,
    headers: { "Content-Type": "application/json", ...init?.headers },
  });
  if (!response.ok) {
    // the body of an error response is optional (a field error, a message); it may be absent
    const body: unknown = await response.json().catch(() => undefined);
    throw new ApiError(response.status, `${init?.method ?? "GET"} ${path} failed with ${response.status}`, body);
  }
  return response.status === 204 ? undefined : response.json();
}
