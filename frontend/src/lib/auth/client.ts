"use client";
import type { AuthenticatedUser, BackendRole } from "@/types/auth";
import { ApiError, messageFromPayload } from "@/lib/api/errors";

export type RegisterInput = {
  username: string;
  email: string;
  password: string;
  role: Extract<BackendRole, "farmer" | "buyer" | "transporter">;
  phone: string;
  full_name: string;
  district: string;
};

async function authRequest<T>(path: string, body?: unknown): Promise<T> {
  let response: Response;
  try {
    response = await fetch(path, {
      method: body === undefined ? "GET" : "POST",
      headers: body === undefined ? { Accept: "application/json" } : { Accept: "application/json", "Content-Type": "application/json" },
      body: body === undefined ? undefined : JSON.stringify(body),
      credentials: "same-origin",
      cache: "no-store",
    });
  } catch { throw new ApiError(0, "Unable to reach the AgriLink service. Check your connection and try again."); }
  const text = await response.text();
  let payload: unknown;
  if (text) { try { payload = JSON.parse(text) as unknown; } catch { payload = text; } }
  if (!response.ok) throw new ApiError(response.status, messageFromPayload(payload), payload);
  return payload as T;
}
export const authClient = {
  login: (username: string, password: string) =>
    authRequest<{ user: AuthenticatedUser }>("/api/auth/login", { username, password }),
  register: (input: RegisterInput) =>
    authRequest<{ user: AuthenticatedUser }>("/api/auth/register", input),
  session: () => authRequest<{ user: AuthenticatedUser | null }>("/api/auth/session"),
  sessionOrNull: async (): Promise<AuthenticatedUser | null> => {
    try { return (await authRequest<{ user: AuthenticatedUser | null }>("/api/auth/session")).user; }
    catch (error) { if (error instanceof ApiError && error.status === 401) return null; throw error; }
  },
  logout: () => authRequest<{ signedOut: true }>("/api/auth/logout", {}),
};
