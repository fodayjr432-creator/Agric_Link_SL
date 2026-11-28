import { describe, expect, it } from "vitest";
import { accessCookieOptions, accessTokenExpiry, clearAccessCookieOptions, isSameOriginRequest } from "./cookies";

describe("BFF session safeguards", () => {
  it("uses an HttpOnly, same-site cookie with a root path", () => {
    expect(accessCookieOptions(60)).toMatchObject({ httpOnly: true, sameSite: "lax", path: "/", maxAge: 60 });
  });
  it("rejects absent and cross-origin mutation requests", () => {
    expect(isSameOriginRequest(new Request("http://localhost:3000/api/auth/logout"))).toBe(false);
    expect(isSameOriginRequest(new Request("http://localhost:3000/api/auth/logout", {
      method: "POST", headers: { origin: "https://attacker.example", host: "localhost:3000" },
    }))).toBe(false);
  });
  it("accepts a matching same-origin request", () => {
    expect(isSameOriginRequest(new Request("http://localhost:3000/api/auth/logout", {
      method: "POST", headers: { origin: "http://localhost:3000", host: "localhost:3000" },
    }))).toBe(true);
  });
  it("reads only an expiry claim for cookie lifetime calculation", () => {
    const payload = Buffer.from(JSON.stringify({ exp: 1_900_000_000 })).toString("base64url");
    expect(accessTokenExpiry("header." + payload + ".signature")).toBe(1_900_000_000);
    expect(accessTokenExpiry("invalid")).toBeUndefined();
  });
  it("clears the access cookie with an immediate expiry", () => {
    const options = clearAccessCookieOptions();
    expect(options).toMatchObject({ httpOnly: true, sameSite: "lax", path: "/", maxAge: 0 });
    expect(options.expires?.getTime()).toBe(0);
  });
});
