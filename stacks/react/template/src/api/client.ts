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

export async function request(path: string, init?: RequestInit): Promise<unknown> {
  const response = await fetch(path, {
    ...init,
    headers: { "Content-Type": "application/json", ...init?.headers },
  });
  const body: unknown = response.status === 204 ? undefined : await response.json().catch(() => undefined);
  if (!response.ok) {
    throw new ApiError(response.status, `${init?.method ?? "GET"} ${path} failed with ${response.status}`, body);
  }
  return body;
}
