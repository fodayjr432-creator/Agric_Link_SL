import { NextResponse } from "next/server";
import { requestDjango } from "@/lib/api/django";
import { readLimitedBody } from "@/lib/api/read-limited-body";
import { accessCookieOptions, accessTokenExpiry, ACCESS_COOKIE, isSameOriginRequest } from "@/lib/auth/cookies";
import { ApiError, messageFromPayload } from "@/lib/api/errors";

type LoginPayload = { user?: unknown; tokens?: { access?: unknown } };
export async function POST(request: Request) {
  const noStore = { "Cache-Control": "no-store" };
  if (!isSameOriginRequest(request)) return NextResponse.json({ error: "Request origin is not allowed." }, { status: 403, headers: noStore });
  if (!request.headers.get("content-type")?.toLowerCase().startsWith("application/json")) {
    return NextResponse.json({ error: "Expected a JSON request." }, { status: 415, headers: noStore });
  }
  const contentLength = Number(request.headers.get("content-length") ?? 0);
  if (contentLength > 8_192) return NextResponse.json({ error: "Request body is too large." }, { status: 413, headers: noStore });
  const body = await readLimitedBody(request, 8_192);
  if (!body.ok) return NextResponse.json({ error: "Request body is too large or unreadable." }, { status: 413, headers: noStore });
  let input: unknown;
  try { input = JSON.parse(new TextDecoder().decode(body.body)) as unknown; } catch {
    return NextResponse.json({ error: "Invalid JSON request." }, { status: 400, headers: noStore });
  }
  if (!input || typeof input !== "object" || Array.isArray(input)) {
    return NextResponse.json({ error: "Username and password are required." }, { status: 400, headers: noStore });
  }
  const credentials = input as { username?: unknown; password?: unknown };
  if (typeof credentials.username !== "string" || !credentials.username.trim() || typeof credentials.password !== "string" || !credentials.password) {
    return NextResponse.json({ error: "Username and password are required." }, { status: 400, headers: noStore });
  }
  try {
    const payload = await requestDjango<LoginPayload>("/auth/login/", {
      method: "POST", body: JSON.stringify({ username: credentials.username.trim(), password: credentials.password }),
    });
    const access = payload.tokens?.access;
    const expiresAt = typeof access === "string" ? accessTokenExpiry(access) : undefined;
    if (typeof access !== "string" || !expiresAt || expiresAt <= Math.floor(Date.now() / 1000)) {
      return NextResponse.json({ error: "The authentication service returned an invalid session." }, { status: 502, headers: noStore });
    }
    const response = NextResponse.json({ user: payload.user }, { headers: noStore });
    response.cookies.set(ACCESS_COOKIE, access, accessCookieOptions(expiresAt - Math.floor(Date.now() / 1000)));
    return response;
  } catch (error) {
    const status = error instanceof ApiError ? error.status : 502;
    const message = error instanceof ApiError ? error.message : messageFromPayload(error);
    return NextResponse.json({ error: message }, { status, headers: noStore });
  }
}
