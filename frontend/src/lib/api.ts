/** Empty in the exported build, which FastAPI serves from the same origin as the API. */
export const API_BASE = process.env.NEXT_PUBLIC_API_BASE ?? "";

/** A failed API call: `status` is 0 when the server could not be reached. */
export class ApiError extends Error {
  readonly status: number;

  constructor(message: string, status: number) {
    super(message);
    this.status = status;
  }
}

const unauthorizedListeners = new Set<() => void>();

/** Called whenever the API answers 401, which means the session has ended. */
export function onUnauthorized(listener: () => void) {
  unauthorizedListeners.add(listener);
  return () => unauthorizedListeners.delete(listener);
}

type Options = Omit<RequestInit, "body"> & {
  /** Sent as the JSON body. */
  json?: unknown;
  /** Leave a 401 to the caller instead of signing the user out everywhere. */
  quiet401?: boolean;
};

/** The server's message: a string, or a list of validation problems, whose first is shown. */
function errorMessage(detail: unknown): string | null {
  if (typeof detail === "string") return detail;
  const message: unknown = Array.isArray(detail) ? detail[0]?.msg : null;
  if (typeof message !== "string") return null;
  const text = message.replace(/^Value error, /, "");
  return text.charAt(0).toUpperCase() + text.slice(1);
}

/**
 * Calls the API with the session cookie and JSON, and returns the parsed body (or
 * undefined for 204). Throws `ApiError` with the server's `detail` when it has one.
 */
export async function api<T>(path: string, { json, headers, quiet401 = false, ...rest }: Options = {}): Promise<T> {
  let response: Response;
  try {
    response = await fetch(`${API_BASE}${path}`, {
      ...rest,
      // "include" so the cookie also goes to the API from the dev server on another port.
      credentials: "include",
      headers: json === undefined ? headers : { "Content-Type": "application/json", ...headers },
      body: json === undefined ? undefined : JSON.stringify(json),
    });
  } catch {
    throw new ApiError("The server could not be reached. Check that it is running and try again.", 0);
  }
  if (response.status === 401 && !quiet401) unauthorizedListeners.forEach((listener) => listener());
  if (!response.ok) {
    const body = await response.json().catch(() => null);
    throw new ApiError(errorMessage(body?.detail) ?? "Something went wrong. Try again.", response.status);
  }
  return response.status === 204 ? (undefined as T) : response.json();
}
