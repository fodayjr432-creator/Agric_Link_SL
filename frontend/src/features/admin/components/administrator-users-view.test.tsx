import { render, screen, waitFor } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { describe, expect, it, vi } from "vitest";
import { adminApi } from "@/lib/admin/api";
import { AdministratorUsersView } from "./administrator-users-view";
import type { AdminUser } from "@/lib/admin/types";

vi.mock("@/lib/admin/api", () => ({ adminApi: { users: vi.fn(), deactivateUser: vi.fn() } }));

const admin: AdminUser = {
  id: "admin-1", username: "admin", email: "admin@example.com", role: "administrator",
  phone: "+23277000000", full_name: "Admin One", district: "Western Area Urban",
  is_active: true, created_at: "", updated_at: "",
};
const farmer: AdminUser = { ...admin, id: "farmer-1", username: "amina", role: "farmer", full_name: "Amina Kamara" };

describe("AdministratorUsersView", () => {
  it("loads users and applies the backend role filter", async () => {
    const userEventInstance = userEvent.setup();
    vi.mocked(adminApi.users).mockResolvedValue([admin, farmer]);
    render(<AdministratorUsersView currentUserId={admin.id} />);
    expect(await screen.findByText("amina")).toBeInTheDocument();
    await userEventInstance.selectOptions(screen.getByLabelText("Filter by role"), "farmer");
    await waitFor(() => expect(adminApi.users).toHaveBeenCalledWith("farmer"));
  });

  it("shows an error state when user loading fails", async () => {
    vi.mocked(adminApi.users).mockRejectedValue(new Error("Users unavailable"));
    render(<AdministratorUsersView currentUserId={admin.id} />);
    expect(await screen.findByText("Unable to load users")).toBeInTheDocument();
    expect(screen.getByText("Users unavailable")).toBeInTheDocument();
  });
});