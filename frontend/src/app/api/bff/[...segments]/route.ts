import { cookies } from "next/headers";
import { NextResponse } from "next/server";
import { ACCESS_COOKIE, clearAccessCookieOptions, isSameOriginRequest } from "@/lib/auth/cookies";
import { ApiError } from "@/lib/api/errors";
import { upstreamFetch } from "@/lib/api/django";
import { readLimitedBody } from "@/lib/api/read-limited-body";
import { isPublicReadRule, resolveApiRule } from "@/lib/api/path-policy";

type Context = { params: Promise<{ segments: string[] }> };
const MAX_BODY_BYTES = 1_000_000;
async function forward(request: Request, context: Context) {
  const { segments } = await context.params;
  const method = request.method.toUpperCase();
  const apiPath = segments.join("/");
  const rule = resolveApiRule(method, apiPath);
  if (!rule) return NextResponse.json({ error: "This API operation is not available through the frontend." }, { status: 404 });
  const safeRead = method === "GET" && isPublicReadRule(rule);
  if (method !== "GET" && !isSameOriginRequest(request)) return NextResponse.json({ error: "Request origin is not allowed." }, { status: 403 });

  const token = (await cookies()).get(ACCESS_COOKIE)?.value;
  if (!safeRead && !token) return NextResponse.json({ error: "Authentication required." }, { status: 401 });

  const headers = new Headers();
  const contentType = request.headers.get("content-type");
  if (contentType?.toLowerCase().startsWith("application/json")) headers.set("Content-Type", "application/json");
  let body: ArrayBuffer | undefined;
  if (!["GET", "HEAD"].includes(method)) {
    const contentLength = Number(request.headers.get("content-length") ?? 0);
    if (contentLength > MAX_BODY_BYTES) return NextResponse.json({ error: "Request body is too large." }, { status: 413 });
    const limitedBody = await readLimitedBody(request, MAX_BODY_BYTES);
    if (!limitedBody.ok) return NextResponse.json({ error: "Request body is too large or unreadable." }, { status: 413 });
    body = limitedBody.body;
  }

  const encodedPath = segments.map((segment) => encodeURIComponent(segment)).join("/");
  const search = new URL(request.url).search;
  try {
    const upstream = await upstreamFetch("/" + encodedPath + "/" + search, { method, headers, body }, token);
    if (upstream.status >= 500) {
      return NextResponse.json({ error: "The AgriLink service is temporarily unavailable." }, { status: 502, headers: { "Cache-Control": "no-store" } });
    }
    const text = await upstream.text();
    const response = new NextResponse(text || null, {
      status: upstream.status,
      headers: { "Content-Type": upstream.headers.get("content-type") ?? "application/json", "Cache-Control": "no-store" },
    });
    if (upstream.status === 401) response.cookies.set(ACCESS_COOKIE, "", clearAccessCookieOptions());
    return response;
  } catch (error) {
    const status = error instanceof ApiError ? error.status : 502;
    const message = error instanceof Error ? error.message : "The AgriLink service is temporarily unavailable.";
    return NextResponse.json({ error: message }, { status, headers: { "Cache-Control": "no-store" } });
  }
}
export const GET = forward;
export const POST = forward;
export const PATCH = forward;
export const DELETE = forward;
