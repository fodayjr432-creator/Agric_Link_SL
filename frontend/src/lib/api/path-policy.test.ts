import { describe, expect, it } from "vitest";
import { isPublicReadRule, resolveApiRule } from "./path-policy";

describe("BFF endpoint policy", () => {
  it("allows public marketplace reads without marking mutations public", () => {
    expect(isPublicReadRule(resolveApiRule("GET", "marketplace/listings"))).toBe(true);
    expect(resolveApiRule("POST", "marketplace/listings")).toBeUndefined();
  });
  it("allows only known order lifecycle operations", () => {
    const cancelPath = "orders/123e4567-e89b-12d3-a456-426614174000/cancel";
    expect(resolveApiRule("POST", cancelPath)).toBeDefined();
    expect(resolveApiRule("PATCH", cancelPath)).toBeUndefined();
    expect(resolveApiRule("POST", "orders/123/not-a-real-transition")).toBeUndefined();
  });
  it("keeps escrow release and buyer delivery confirmation behind authenticated rules", () => {
    const uuid = "123e4567-e89b-12d3-a456-426614174000";
    expect(isPublicReadRule(resolveApiRule("POST", "payments/" + uuid + "/release"))).toBe(false);
    expect(isPublicReadRule(resolveApiRule("POST", "deliveries/" + uuid + "/confirm"))).toBe(false);
  });
  it("does not permit arbitrary backend paths", () => {
    expect(resolveApiRule("GET", "admin/")).toBeUndefined();
    expect(resolveApiRule("GET", "users")).toBeUndefined();
  });
});
