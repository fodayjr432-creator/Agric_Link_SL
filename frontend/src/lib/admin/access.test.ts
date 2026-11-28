import { describe, expect, it } from "vitest";
import { canDeactivateUser } from "./access";
import type { AdminUser } from "./types";

const admin: AdminUser = {
  id: "admin-1", username: "admin", email: "admin@example.com", role: "administrator",
  phone: "+23277000000", full_name: "Admin One", district: "Western Area Urban",
  is_active: true, created_at: "", updated_at: "",
};

const farmer: AdminUser = {
  ...admin, id: "farmer-1", username: "amina", role: "farmer", full_name: "Amina Kamara",
};

describe("administrator deactivation guard", () => {
  it("never allows self-deactivation", () => {
    expect(canDeactivateUser(admin, admin.id, 2)).toBe(false);
  });

  it("does not allow deactivating an already-inactive account", () => {
    expect(canDeactivateUser({ ...farmer, is_active: false }, admin.id, 2)).toBe(false);
  });

  it("blocks administrator deactivation when only one active administrator remains", () => {
    expect(canDeactivateUser({ ...admin, id: "admin-2" }, admin.id, 1)).toBe(false);
  });

  it("allows administrator deactivation when another active administrator remains", () => {
    expect(canDeactivateUser({ ...admin, id: "admin-2" }, admin.id, 2)).toBe(true);
  });

  it("allows deactivating an active non-administrator", () => {
    expect(canDeactivateUser(farmer, admin.id, 1)).toBe(true);
  });
});