import { NextResponse } from "next/server";
import { cookies } from "next/headers";
import { requestDjango } from "@/lib/api/django";
import { ACCESS_COOKIE, clearAccessCookieOptions } from "@/lib/auth/cookies";
import { ApiError } from "@/lib/api/errors";
import type { AuthenticatedUser } from "@/types/auth";
export async function GET() {
  const cookieStore = await cookies();
  const token = cookieStore.get(ACCESS_COOKIE)?.value;
  if (!token) return NextResponse.json({ user: null }, { status: 401, headers: { "Cache-Control": "no-store" } });
  try {
    const user = await requestDjango<AuthenticatedUser>("/auth/profile/", {}, token);
    return NextResponse.json({ user }, { headers: { "Cache-Control": "no-store" } });
  } catch (error) {
    const status = error instanceof ApiError ? error.status : 502;
    const response = NextResponse.json({ user: null, error: error instanceof Error ? error.message : "Session lookup failed." }, { status, headers: { "Cache-Control": "no-store" } });
    if (status === 401) response.cookies.set(ACCESS_COOKIE, "", clearAccessCookieOptions());
    return response;
  }
}
