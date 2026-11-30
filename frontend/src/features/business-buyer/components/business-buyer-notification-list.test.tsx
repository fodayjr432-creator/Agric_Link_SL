import { describe, expect, it, vi } from "vitest";
import { render, screen, waitFor } from "@testing-library/react";
import { BusinessBuyerNotificationList } from "./business-buyer-notification-list";
import { buyerApi } from "@/lib/buyer/api";

vi.mock("@/lib/buyer/api", () => ({
  buyerApi: {
    notifications: vi.fn(),
    markNotificationRead: vi.fn(),
  },
}));

const notifications = [
  { id: "n-1", user: "u-1", message: "Your order was accepted.", notification_type: "order", is_read: false, created_at: "2026-11-28T10:00:00Z" },
  { id: "n-2", user: "u-1", message: "New platform update.", notification_type: "info", is_read: true, created_at: "2026-11-27T10:00:00Z" },
];

describe("BusinessBuyerNotificationList", () => {
  it("renders notifications and reports unread count", async () => {
    vi.mocked(buyerApi.notifications).mockResolvedValue(notifications as never);
    render(<BusinessBuyerNotificationList />);
    await waitFor(() => expect(screen.getByText("Notifications")).toBeInTheDocument());
    expect(screen.getByText("1 unread")).toBeInTheDocument();
    expect(screen.getByText("Your order was accepted.")).toBeInTheDocument();
    expect(screen.getByText("New platform update.")).toBeInTheDocument();
  });

  it("marks a notification as read when opened", async () => {
    vi.mocked(buyerApi.notifications).mockResolvedValue(notifications as never);
    vi.mocked(buyerApi.markNotificationRead).mockResolvedValue({ ...notifications[0], is_read: true } as never);
    render(<BusinessBuyerNotificationList />);
    await waitFor(() => expect(screen.getByText("Your order was accepted.")).toBeInTheDocument());
    const element = await screen.findByText("Your order was accepted.");
    element.click();
    await waitFor(() => expect(vi.mocked(buyerApi.markNotificationRead)).toHaveBeenCalledWith("n-1"));
  });

  it("shows empty state without notifications", async () => {
    vi.mocked(buyerApi.notifications).mockResolvedValue([] as never);
    render(<BusinessBuyerNotificationList />);
    await waitFor(() => expect(screen.getByText("No notifications")).toBeInTheDocument());
  });

  it("shows error state when loading fails", async () => {
    vi.mocked(buyerApi.notifications).mockRejectedValue(new Error("Notifications unavailable"));
    render(<BusinessBuyerNotificationList />);
    await waitFor(() => expect(screen.getByText("Notifications unavailable")).toBeInTheDocument());
  });
});