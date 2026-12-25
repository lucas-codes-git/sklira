import type { AuthToken } from "../types";

const API_BASE_URL = import.meta.env.VITE_API_BASE_URL ?? "/api";

export class ApiError extends Error {
  constructor(
    message: string,
    public readonly status: number,
  ) {
    super(message);
    this.name = "ApiError";
  }
}

function errorMessage(payload: unknown): string {
  if (typeof payload === "string" && payload.trim()) {
    return payload;
  }

  if (typeof payload === "object" && payload !== null && "detail" in payload) {
    const detail = payload.detail;
    if (typeof detail === "string") {
      return detail;
    }
    if (Array.isArray(detail)) {
      return detail
        .map((item) =>
          typeof item === "object" && item !== null && "msg" in item
            ? String(item.msg)
            : String(item),
        )
        .join(", ");
    }
  }

  return "The request could not be completed.";
}

async function request<T>(
  path: string,
  token: string | null,
  options: RequestInit = {},
): Promise<T> {
  const headers = new Headers(options.headers);
  if (token) {
    headers.set("Authorization", `Bearer ${token}`);
  }
  if (options.body && !(options.body instanceof URLSearchParams)) {
    headers.set("Content-Type", "application/json");
  }

  const response = await fetch(`${API_BASE_URL}${path}`, {
    ...options,
    headers,
  });

  if (response.status === 204) {
    return undefined as T;
  }

  const responseText = await response.text();
  let payload: unknown = responseText;
  if (responseText) {
    try {
      payload = JSON.parse(responseText) as unknown;
    } catch {
      payload = responseText;
    }
  }

  if (!response.ok) {
    throw new ApiError(errorMessage(payload), response.status);
  }

  return payload as T;
}

export const api = {
  get<T>(path: string, token: string): Promise<T> {
    return request<T>(path, token);
  },

  post<T>(path: string, token: string, body?: unknown): Promise<T> {
    return request<T>(path, token, {
      method: "POST",
      ...(body === undefined ? {} : { body: JSON.stringify(body) }),
    });
  },

  patch<T>(path: string, token: string, body: unknown): Promise<T> {
    return request<T>(path, token, {
      method: "PATCH",
      body: JSON.stringify(body),
    });
  },

  delete<T>(path: string, token: string): Promise<T> {
    return request<T>(path, token, { method: "DELETE" });
  },
};

export async function login(email: string, password: string): Promise<AuthToken> {
  const form = new URLSearchParams({
    username: email,
    password,
  });
  return request<AuthToken>("/auth/login", null, {
    method: "POST",
    body: form,
  });
}
