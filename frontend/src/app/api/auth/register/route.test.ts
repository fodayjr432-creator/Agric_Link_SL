import { describe, expect, it, vi } from "vitest";
import { ApiError } from "@/lib/api/errors";
import { requestDjango } from "@/lib/api/django";
import { ACCESS_COOKIE } from "@/lib/auth/cookies";
import { POST } from "./route";

vi.mock("@/lib/api/django", () => ({ requestDjango: vi.fn() }));

const access = "header." + Buffer.from(JSON.stringify({ exp: Math.floor(Date.now() / 1000) + 3600 })).toString("base64url") + ".signature";
const user = {
  id: "user-1", username: "amina", email: "amina@example.com", role: "farmer",
  phone: "+23277000000", full_name: "Amina Kamara", district: "Eastern", is_active: true,
};

function registerRequest(body: unknown, origin = "http://localhost:3000") {
  return new Request("http://localhost:3000/api/auth/register", {
    method: "POST",
    headers: { origin, "content-type": "application/json" },
    body: JSON.stringify(body),
  });
}

const validBody = {
  username: "amina", email: "amina@example.com", password: "pass123", role: "farmer",
  phone: "+23277000000", full_name: "Amina Kamara", district: "Eastern",
};

describe("BFF registration route", () => {
  it("sets an HttpOnly access cookie and never returns tokens", async () => {
    vi.mocked(requestDjango).mockResolvedValue({ user, tokens: { refresh: "refresh-token", access } });
    const response = await POST(registerRequest(validBody));
    expect(response.status).toBe(201);
    expect(response.cookies.get(ACCESS_COOKIE)?.value).toBe(access);
    expect(response.cookies.get(ACCESS_COOKIE)?.httpOnly).toBe(true);
    const text = await response.text();
    expect(text).not.toContain(access);
    expect(text).not.toContain("refresh-token");
    expect(JSON.parse(text)).toEqual({ user });
  });

  it("returns field-level backend validation errors", async () => {
    vi.mocked(requestDjango).mockRejectedValue(new ApiError(400, "Please correct the highlighted fields.", {
      email: ["Email 'amina@example.com' is already registered"],
    }));
    const response = await POST(registerRequest(validBody));
    expect(response.status).toBe(400);
    await expect(response.json()).resolves.toEqual({
      error: "Please correct the highlighted fields.",
      fields: { email: "Email 'amina@example.com' is already registered" },
    });
  });

  it("rejects administrator registration before forwarding", async () => {
    const response = await POST(registerRequest({ ...validBody, role: "administrator" }));
    expect(response.status).toBe(400);
    expect(requestDjango).not.toHaveBeenCalled();
  });

  it("rejects cross-origin registration", async () => {
    const response = await POST(registerRequest(validBody, "https://attacker.example"));
    expect(response.status).toBe(403);
    expect(requestDjango).not.toHaveBeenCalled();
  });
});