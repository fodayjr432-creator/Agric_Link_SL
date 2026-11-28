export const ACCESS_COOKIE = process.env.NODE_ENV === "production" ? "__Host-agrilink_access" : "agrilink_access";
export function accessCookieOptions(maxAge: number) {
  return { httpOnly: true, secure: process.env.NODE_ENV === "production", sameSite: "lax" as const, path: "/", maxAge };
}
export function clearAccessCookieOptions() {
  return { ...accessCookieOptions(0), expires: new Date(0) };
}
export function accessTokenExpiry(token: string): number | undefined {
  try {
    const payloadPart = token.split(".")[1];
    if (!payloadPart) return undefined;
    const payload = JSON.parse(Buffer.from(payloadPart, "base64url").toString("utf8")) as { exp?: unknown };
    return typeof payload.exp === "number" && Number.isFinite(payload.exp) ? payload.exp : undefined;
  } catch { return undefined; }
}
export function isSameOriginRequest(request: Request): boolean {
  const origin = request.headers.get("origin");
  if (!origin) return false;
  try {
    const parsedOrigin = new URL(origin);
    const requestUrl = new URL(request.url);
    const expectedHost = request.headers.get("x-forwarded-host") ?? request.headers.get("host") ?? requestUrl.host;
    const expectedProtocol = request.headers.get("x-forwarded-proto") ?? requestUrl.protocol.slice(0, -1);
    return parsedOrigin.host === expectedHost && parsedOrigin.protocol === expectedProtocol + ":";
  } catch { return false; }
}
