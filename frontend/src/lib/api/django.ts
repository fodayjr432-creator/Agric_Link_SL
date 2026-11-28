import "server-only";
import { ApiError, toApiError } from "./errors";

function apiOrigin(): URL {
  const value = process.env.DJANGO_API_BASE_URL;
  if (!value) throw new ApiError(503, "The backend API is not configured.");
  let url: URL;
  try { url = new URL(value); } catch { throw new ApiError(503, "The backend API configuration is invalid."); }
  if (!["http:", "https:"].includes(url.protocol) || url.username || url.password || url.search || url.hash || (url.pathname !== "/" && url.pathname !== "")) {
    throw new ApiError(503, "The backend API configuration is invalid.");
  }
  if (process.env.NODE_ENV === "production" && url.protocol !== "https:") {
    throw new ApiError(503, "The backend API must use HTTPS in production.");
  }
  return url;
}
export async function upstreamFetch(pathAndQuery: string, init: RequestInit = {}, accessToken?: string): Promise<Response> {
  if (!pathAndQuery.startsWith("/") || pathAndQuery.startsWith("//") || pathAndQuery.includes("..")) {
    throw new ApiError(400, "Invalid backend API path.");
  }
  const target = new URL("/api" + pathAndQuery, apiOrigin());
  const headers = new Headers(init.headers);
  headers.set("Accept", "application/json");
  if (accessToken) headers.set("Authorization", "Bearer " + accessToken);
  if (init.body && !headers.has("Content-Type")) headers.set("Content-Type", "application/json");
  try {
    return await fetch(target, { ...init, headers, cache: "no-store", signal: init.signal ?? AbortSignal.timeout(15_000) });
  } catch {
    throw new ApiError(502, "The AgriLink service is temporarily unavailable.");
  }
}
export async function requestDjango<T>(path: string, init: RequestInit = {}, accessToken?: string): Promise<T> {
  const response = await upstreamFetch(path, init, accessToken);
  const text = await response.text();
  let payload: unknown = undefined;
  if (text) {
    try { payload = JSON.parse(text) as unknown; } catch { payload = text; }
  }
  if (!response.ok) throw toApiError(response.status, payload);
  return payload as T;
}
