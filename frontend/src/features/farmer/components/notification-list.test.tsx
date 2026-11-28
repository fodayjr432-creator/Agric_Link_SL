import { render, screen, fireEvent, waitFor } from "@testing-library/react";
import { describe, expect, it, vi } from "vitest";
import { NotificationList } from "./notification-list";
import { farmerApi } from "@/lib/farmer/api";

vi.mock("@/lib/farmer/api", () => ({ farmerApi: { notifications: vi.fn(), markNotificationRead: vi.fn() } }));

const notifications = [
  { id: "n-1", user: "u-1", message: "Your rice order was accepted.", notification_type: "order", is_read: false, created_at: "2026-11-28T10:00:00Z" },
  { id: "n-2", user: "u-1", message: "New buyer message.", notification_type: "message", is_read: true, created_at: "2026-11-27T10:00:00Z" },
];

describe("NotificationList", () => {
  it("renders notifications and reports unread count", async () => {
    vi.mocked(farmerApi.notifications).mockResolvedValue(notifications as never);
    render(<NotificationList />);
    expect(await screen.findByText("Your rice order was accepted.")).toBeInTheDocument();
    expect(screen.getByText(/1 unread/)).toBeInTheDocument();
  });

  it("marks a notification as read when opened", async () => {
    vi.mocked(farmerApi.notifications).mockResolvedValue(notifications as never);
    vi.mocked(farmerApi.markNotificationRead).mockResolvedValue({ ...notifications[0], is_read: true } as never);
    render(<NotificationList />);
    await screen.findByText("Your rice order was accepted.");
    fireEvent.click(screen.getByText("Your rice order was accepted."));
    await waitFor(() => expect(vi.mocked(farmerApi.markNotificationRead)).toHaveBeenCalledWith("n-1"));
  });

  it("shows empty state without notifications", async () => {
    vi.mocked(farmerApi.notifications).mockResolvedValue([] as never);
    render(<NotificationList />);
    expect(await screen.findByText("No notifications")).toBeInTheDocument();
  });

  it("shows an error state when the backend fails", async () => {
    vi.mocked(farmerApi.notifications).mockRejectedValue(new Error("Notifications unavailable"));
    render(<NotificationList />);
    expect(await screen.findByText("Notifications unavailable")).toBeInTheDocument();
  });
});
