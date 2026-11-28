"use client";
import { ApiError, messageFromPayload } from "./errors";
export async function browserApiRequest<T>(path: string, init: RequestInit = {}): Promise<T> {
  if (path.startsWith("/") || path.includes("..") || path.includes("://")) throw new ApiError(400, "Invalid frontend API path.");
  const [pathname, query = ""] = path.split("?", 2);
  const segments = pathname.split("/").filter(Boolean).map(encodeURIComponent);
  if (!segments.length) throw new ApiError(400, "Invalid frontend API path.");
  const headers = new Headers(init.headers);
  headers.set("Accept", "application/json");
  if (init.body && !headers.has("Content-Type")) headers.set("Content-Type", "application/json");
  let response: Response;
  try {
    response = await fetch("/api/bff/" + segments.join("/") + (query ? "?" + query : ""), {
      ...init, headers, credentials: "same-origin", cache: "no-store",
    });
  } catch {
    throw new ApiError(0, "Unable to reach the AgriLink service. Check your connection and try again.");
  }
  const text = await response.text();
  let payload: unknown;
  if (text) { try { payload = JSON.parse(text) as unknown; } catch { payload = text; } }
  if (!response.ok) throw new ApiError(response.status, messageFromPayload(payload), payload);
  return payload as T;
}
