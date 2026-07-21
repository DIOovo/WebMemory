import type { BackendHealthResponse, PagePayload, SavePageResponse } from "../types/page";

const API_BASE_URL = "http://127.0.0.1:8765";

export class SavePageError extends Error {
  constructor(
    message: string,
    public readonly reason: "backend_unavailable" | "api_error" | "connection_failed"
  ) {
    super(message);
    this.name = "SavePageError";
  }
}

export async function savePage(page: PagePayload): Promise<SavePageResponse> {
  let response: Response;
  try {
    response = await fetch(`${API_BASE_URL}/api/save-page`, {
      method: "POST",
      headers: {
        "Content-Type": "application/json"
      },
      body: JSON.stringify(page)
    });
  } catch (error) {
    if (error instanceof TypeError) {
      throw new SavePageError(
        "Backend unavailable. Please start WebMemory backend.",
        "backend_unavailable"
      );
    }
    throw new SavePageError("Connection failed.", "connection_failed");
  }

  if (!response.ok) {
    const detail = await safeReadError(response);
    throw new SavePageError(detail || `Save failed with status ${response.status}`, "api_error");
  }

  return response.json() as Promise<SavePageResponse>;
}

export async function checkBackend(): Promise<boolean> {
  try {
    const response = await fetch(`${API_BASE_URL}/api/health`, {
      method: "GET",
      cache: "no-store"
    });
    if (!response.ok) {
      return false;
    }
    const body = (await response.json()) as BackendHealthResponse;
    return body.ok === true;
  } catch {
    return false;
  }
}

async function safeReadError(response: Response): Promise<string> {
  try {
    const body = await response.json();
    if (typeof body?.detail === "string") {
      return body.detail;
    }
  } catch {
    // Ignore non-JSON error bodies.
  }
  return "";
}
