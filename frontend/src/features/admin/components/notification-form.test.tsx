import { render, screen, waitFor } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { describe, expect, it, vi } from "vitest";
import { adminApi } from "@/lib/admin/api";
import { NotificationForm } from "./notification-form";
import type { AdminUser } from "@/lib/admin/types";

vi.mock("@/lib/admin/api", () => ({ adminApi: { sendNotification: vi.fn() } }));

const user: AdminUser = {
  id: "farmer-1", username: "amina", email: "amina@example.com", role: "farmer",
  phone: "+23277000000", full_name: "Amina Kamara", district: "Eastern",
  is_active: true, created_at: "", updated_at: "",
};

describe("NotificationForm", () => {
  it("sends a notification to one selected user", async () => {
    const userEventInstance = userEvent.setup();
    const onSent = vi.fn();
    vi.mocked(adminApi.sendNotification).mockResolvedValue({} as never);
    render(<NotificationForm users={[user]} onSent={onSent} />);
    await userEventInstance.selectOptions(screen.getByLabelText("Recipient"), user.id);
    await userEventInstance.type(screen.getByLabelText("Message"), "Your order is ready");
    await userEventInstance.click(screen.getByRole("button", { name: "Send notification" }));
    await waitFor(() => expect(adminApi.sendNotification).toHaveBeenCalledWith({ user_id: user.id, message: "Your order is ready", notification_type: "info" }));
    await waitFor(() => expect(onSent).toHaveBeenCalled());
  });

  it("requires a message", async () => {
    const userEventInstance = userEvent.setup();
    render(<NotificationForm users={[user]} onSent={() => undefined} />);
    await userEventInstance.selectOptions(screen.getByLabelText("Recipient"), user.id);
    await userEventInstance.click(screen.getByRole("button", { name: "Send notification" }));
    expect(await screen.findByText("Message is required.")).toBeInTheDocument();
    expect(adminApi.sendNotification).not.toHaveBeenCalled();
  });
});