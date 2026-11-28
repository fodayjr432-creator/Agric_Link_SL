import { NextResponse } from "next/server";
import { ACCESS_COOKIE, clearAccessCookieOptions, isSameOriginRequest } from "@/lib/auth/cookies";
export async function POST(request: Request) {
  if (!isSameOriginRequest(request)) return NextResponse.json({ error: "Request origin is not allowed." }, { status: 403 });
  const response = NextResponse.json({ signedOut: true }, { headers: { "Cache-Control": "no-store" } });
  response.cookies.set(ACCESS_COOKIE, "", clearAccessCookieOptions());
  return response;
}
