import { describe, expect, it } from "vitest";
import { adminNavigation } from "./admin-navigation";

describe("administrator navigation", () => {
  it("contains only approved Phase 3.4A destinations", () => {
    expect(adminNavigation.map((item) => item.href)).toEqual([
      "/dashboard/administrator",
      "/dashboard/administrator/users",
      "/dashboard/administrator/orders",
      "/dashboard/administrator/market-prices",
      "/dashboard/administrator/notifications",
      "/dashboard/administrator/reports",
      "/dashboard/administrator/activity",
    ]);
  });

  it("does not expose unsupported payment, product moderation or settings pages", () => {
    const labels = adminNavigation.map((item) => item.label);
    expect(labels).not.toContain("Payments");
    expect(labels).not.toContain("Product Moderation");
    expect(labels).not.toContain("Settings");
    expect(adminNavigation.every((item) => !item.disabled)).toBe(true);
  });
});