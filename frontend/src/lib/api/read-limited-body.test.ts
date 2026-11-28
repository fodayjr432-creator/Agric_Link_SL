import { describe, expect, it } from "vitest";
import { readLimitedBody } from "./read-limited-body";

describe("readLimitedBody", () => {
  it("returns a request body that is within the configured limit", async () => {
    const request = new Request("http://localhost/api", { method: "POST", body: "small" });
    const result = await readLimitedBody(request, 10);
    expect(result.ok).toBe(true);
    if (result.ok) expect(new TextDecoder().decode(result.body)).toBe("small");
  });
  it("rejects and cancels a body that exceeds the configured limit", async () => {
    const request = new Request("http://localhost/api", { method: "POST", body: "too large" });
    expect(await readLimitedBody(request, 3)).toEqual({ ok: false });
  });
});
