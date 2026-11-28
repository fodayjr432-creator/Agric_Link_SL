import { afterEach, describe, expect, it, vi } from "vitest";
import { authClient } from "./client";

afterEach(() => vi.unstubAllGlobals());

describe("auth session client", () => {
  it("treats an expired-session 401 as a signed-out browser session", async () => {
    vi.stubGlobal("fetch", vi.fn().mockResolvedValue(new Response(JSON.stringify({ user: null, error: "Session expired" }), {
      status: 401, headers: { "Content-Type": "application/json" },
    })));
    await expect(authClient.sessionOrNull()).resolves.toBeNull();
  });

  it("returns the verified user when the BFF session is valid", async () => {
    const user = {
      id: "user-1", username: "amina", email: "amina@example.com", role: "farmer",
      phone: "+23277000000", full_name: "Amina Kamara", district: "Eastern", is_active: true,
    };
    vi.stubGlobal("fetch", vi.fn().mockResolvedValue(new Response(JSON.stringify({ user }), {
      status: 200, headers: { "Content-Type": "application/json" },
    })));
    await expect(authClient.sessionOrNull()).resolves.toEqual(user);
  });

  it("does not retry or hide non-auth failures", async () => {
    vi.stubGlobal("fetch", vi.fn().mockResolvedValue(new Response("unavailable", { status: 503 })));
    await expect(authClient.sessionOrNull()).rejects.toMatchObject({ status: 503 });
  });
});