import { NextResponse } from "next/server";
import { requestDjango } from "@/lib/api/django";
import { readLimitedBody } from "@/lib/api/read-limited-body";
import { accessCookieOptions, accessTokenExpiry, ACCESS_COOKIE, isSameOriginRequest } from "@/lib/auth/cookies";
import { ApiError, fieldErrorsFromPayload, messageFromPayload } from "@/lib/api/errors";

type RegisterPayload = { user?: unknown; tokens?: { access?: unknown } };
type RegisterCredentials = {
  username?: unknown;
  email?: unknown;
  password?: unknown;
  role?: unknown;
  phone?: unknown;
  full_name?: unknown;
  district?: unknown;
};

export async function POST(request: Request) {
  const noStore = { "Cache-Control": "no-store" };
  if (!isSameOriginRequest(request)) return NextResponse.json({ error: "Request origin is not allowed." }, { status: 403, headers: noStore });
  if (!request.headers.get("content-type")?.toLowerCase().startsWith("application/json")) {
    return NextResponse.json({ error: "Expected a JSON request." }, { status: 415, headers: noStore });
  }
  const contentLength = Number(request.headers.get("content-length") ?? 0);
  if (contentLength > 16_384) return NextResponse.json({ error: "Request body is too large." }, { status: 413, headers: noStore });
  const body = await readLimitedBody(request, 16_384);
  if (!body.ok) return NextResponse.json({ error: "Request body is too large or unreadable." }, { status: 413, headers: noStore });
  let input: unknown;
  try { input = JSON.parse(new TextDecoder().decode(body.body)) as unknown; } catch {
    return NextResponse.json({ error: "Invalid JSON request." }, { status: 400, headers: noStore });
  }
  if (!input || typeof input !== "object" || Array.isArray(input)) {
    return NextResponse.json({ error: "Registration details are required." }, { status: 400, headers: noStore });
  }
  const credentials = input as RegisterCredentials;
  const required = ["username", "email", "password", "role", "phone", "full_name", "district"] as const;
  if (required.some((field) => typeof credentials[field] !== "string" || !(credentials[field] as string).trim())) {
    return NextResponse.json({ error: "All registration fields are required." }, { status: 400, headers: noStore });
  }
  if (credentials.role !== "farmer" && credentials.role !== "buyer") {
    return NextResponse.json({ error: "Role must be farmer or buyer." }, { status: 400, headers: noStore });
  }
  try {
    const payload = await requestDjango<RegisterPayload>("/auth/register/", {
      method: "POST",
      body: JSON.stringify({
        username: (credentials.username as string).trim(),
        email: (credentials.email as string).trim(),
        password: credentials.password,
        role: credentials.role,
        phone: (credentials.phone as string).trim(),
        full_name: (credentials.full_name as string).trim(),
        district: (credentials.district as string).trim(),
      }),
    });
    const access = payload.tokens?.access;
    const expiresAt = typeof access === "string" ? accessTokenExpiry(access) : undefined;
    if (typeof access !== "string" || !expiresAt || expiresAt <= Math.floor(Date.now() / 1000)) {
      return NextResponse.json({ error: "The authentication service returned an invalid session." }, { status: 502, headers: noStore });
    }
    const response = NextResponse.json({ user: payload.user }, { status: 201, headers: noStore });
    response.cookies.set(ACCESS_COOKIE, access, accessCookieOptions(expiresAt - Math.floor(Date.now() / 1000)));
    return response;
  } catch (error) {
    const status = error instanceof ApiError ? error.status : 502;
    const message = error instanceof ApiError ? error.message : messageFromPayload(error);
    const fields = error instanceof ApiError ? fieldErrorsFromPayload(error.payload) : {};
    return NextResponse.json({ error: message, fields }, { status, headers: noStore });
  }
}