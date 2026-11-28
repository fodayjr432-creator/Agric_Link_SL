import { describe, expect, it, vi } from "vitest";
import { browserApiRequest } from "@/lib/api/browser";
import { adminApi } from "./api";

vi.mock("@/lib/api/browser", () => ({ browserApiRequest: vi.fn() }));

describe("administrator API client", () => {
  it("uses the verified BFF paths", async () => {
    vi.mocked(browserApiRequest).mockResolvedValue([] as never);
    await adminApi.users("farmer");
    expect(browserApiRequest).toHaveBeenCalledWith("/auth/users?role=farmer");
  });

  it("posts deactivation without a body", async () => {
    vi.mocked(browserApiRequest).mockResolvedValue({} as never);
    await adminApi.deactivateUser("user-1");
    expect(browserApiRequest).toHaveBeenCalledWith("/auth/users/user-1/deactivate", { method: "POST" });
  });

  it("posts market prices and notifications as JSON", async () => {
    vi.mocked(browserApiRequest).mockResolvedValue({} as never);
    await adminApi.recordMarketPrice({ product_name: "Rice", location: "Kenema", price_per_unit: "5000" });
    expect(browserApiRequest).toHaveBeenCalledWith("/market-prices", expect.objectContaining({ method: "POST" }));
    await adminApi.sendNotification({ user_id: "user-1", message: "Hello", notification_type: "info" });
    expect(browserApiRequest).toHaveBeenCalledWith("/notifications/send", expect.objectContaining({ method: "POST" }));
  });
});