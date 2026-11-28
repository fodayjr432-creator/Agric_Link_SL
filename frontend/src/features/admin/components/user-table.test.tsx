import { render, screen, waitFor } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { describe, expect, it, vi } from "vitest";
import { adminApi } from "@/lib/admin/api";
import { UserTable } from "./user-table";
import type { AdminUser } from "@/lib/admin/types";

vi.mock("@/lib/admin/api", () => ({ adminApi: { deactivateUser: vi.fn() } }));

const admin: AdminUser = {
  id: "admin-1", username: "admin", email: "admin@example.com", role: "administrator",
  phone: "+23277000000", full_name: "Admin One", district: "Western Area Urban",
  is_active: true, created_at: "2026-11-28T10:00:00Z", updated_at: "2026-11-28T10:00:00Z",
};

const farmer: AdminUser = {
  ...admin, id: "farmer-1", username: "amina", email: "amina@example.com", role: "farmer",
  full_name: "Amina Kamara", district: "Eastern",
};

describe("UserTable", () => {
  it("renders users and marks the current administrator", () => {
    render(<UserTable users={[admin, farmer]} currentUserId={admin.id} activeAdminCount={1} onDeactivated={() => undefined} />);
    expect(screen.getByText("admin")).toBeInTheDocument();
    expect(screen.getByText("You")).toBeInTheDocument();
    expect(screen.getByText("amina")).toBeInTheDocument();
    expect(screen.getAllByText("Active")).toHaveLength(2);
  });

  it("requires confirmation and refreshes after deactivation", async () => {
    const userEventInstance = userEvent.setup();
    const onDeactivated = vi.fn();
    vi.mocked(adminApi.deactivateUser).mockResolvedValue({ ...farmer, is_active: false });
    render(<UserTable users={[admin, farmer]} currentUserId={admin.id} activeAdminCount={1} onDeactivated={onDeactivated} />);
    await userEventInstance.click(screen.getByRole("button", { name: "Deactivate" }));
    expect(adminApi.deactivateUser).not.toHaveBeenCalled();
    await userEventInstance.click(screen.getByRole("button", { name: "Confirm" }));
    await waitFor(() => expect(adminApi.deactivateUser).toHaveBeenCalledWith(farmer.id));
    await waitFor(() => expect(onDeactivated).toHaveBeenCalledWith(farmer.id));
  });

  it("shows backend deactivation errors", async () => {
    const userEventInstance = userEvent.setup();
    vi.mocked(adminApi.deactivateUser).mockRejectedValue(new Error("User is already deactivated"));
    render(<UserTable users={[admin, farmer]} currentUserId={admin.id} activeAdminCount={1} onDeactivated={() => undefined} />);
    await userEventInstance.click(screen.getByRole("button", { name: "Deactivate" }));
    await userEventInstance.click(screen.getByRole("button", { name: "Confirm" }));
    expect(await screen.findByText("User is already deactivated")).toBeInTheDocument();
  });

  it("does not offer self-deactivation", () => {
    render(<UserTable users={[admin]} currentUserId={admin.id} activeAdminCount={1} onDeactivated={() => undefined} />);
    expect(screen.queryByRole("button", { name: "Deactivate" })).not.toBeInTheDocument();
  });
});