import { describe, expect, it } from "vitest";
import type { AuthenticatedUser, BuyerProfile, FarmerProfile, TransporterProfile } from "@/types/auth";
import {
  canAccessRoleDashboard,
  dashboardPath,
  destinationForUser,
  isBackendRole,
  isProfileComplete,
  loginPath,
  onboardingPath,
} from "./routing";

const user: AuthenticatedUser = {
  id: "user-1", username: "amina", email: "amina@example.com", role: "farmer",
  phone: "+23277000000", full_name: "Amina Kamara", district: "Eastern", is_active: true,
};

const farmerProfile: FarmerProfile = {
  id: "profile-1", user_id: user.id, username: user.username, farm_location: "Kailahun",
  farm_size_hectares: 2.5, community: "Kailahun", created_at: "", updated_at: "",
};

const buyerProfile: BuyerProfile = {
  id: "profile-2", user_id: user.id, username: user.username, buyer_type: "business",
  business_name: "AgroImport Ltd", created_at: "", updated_at: "",
};
const transporterProfile: TransporterProfile = {
  id: "profile-3", user_id: "transporter-1", username: "driver", vehicle_type: "Truck",
  vehicle_capacity_kg: 1200, operating_locations: "Bo, Kenema", availability_status: "available", created_at: "", updated_at: "",
};

describe("role routing", () => {
  it("recognises only verified backend roles", () => {
    expect(isBackendRole("farmer")).toBe(true);
    expect(isBackendRole("administrator")).toBe(true);
    expect(isBackendRole("business-buyer")).toBe(false);
  });

  it("builds role destinations", () => {
    expect(dashboardPath("buyer")).toBe("/dashboard/buyer");
    expect(onboardingPath("farmer")).toBe("/onboarding/farmer");
    expect(loginPath("expired")).toBe("/login?reason=expired");
    expect(loginPath("loggedOut")).toBe("/login?reason=loggedOut");
  });

  it("allows access only to the matching role dashboard", () => {
    expect(canAccessRoleDashboard("farmer", "farmer")).toBe(true);
    expect(canAccessRoleDashboard("farmer", "buyer")).toBe(false);
    expect(canAccessRoleDashboard("buyer", "transporter")).toBe(false);
    expect(canAccessRoleDashboard("transporter", "farmer")).toBe(false);
    expect(canAccessRoleDashboard("administrator", "administrator")).toBe(true);
    expect(canAccessRoleDashboard("farmer", "business-buyer")).toBe(false);
  });
});

describe("profile completion and redirects", () => {
  it("sends incomplete farmer profiles to onboarding", () => {
    expect(isProfileComplete("farmer", { ...farmerProfile, farm_location: "" })).toBe(false);
    expect(destinationForUser(user, { ...farmerProfile, farm_location: "" })).toBe("/onboarding/farmer");
  });

  it("sends complete farmer profiles to the dashboard", () => {
    expect(isProfileComplete("farmer", farmerProfile)).toBe(true);
    expect(destinationForUser(user, farmerProfile)).toBe("/dashboard/farmer");
  });

  it("treats individual buyers as complete and business buyers as incomplete without a name", () => {
    expect(isProfileComplete("buyer", { ...buyerProfile, buyer_type: "individual", business_name: "" })).toBe(true);
    expect(isProfileComplete("buyer", { ...buyerProfile, business_name: "" })).toBe(false);
    expect(destinationForUser({ ...user, role: "buyer" }, { ...buyerProfile, business_name: "" })).toBe("/onboarding/buyer");
  });

  it("sends complete business buyers to the dashboard", () => {
    expect(destinationForUser({ ...user, role: "buyer" }, buyerProfile)).toBe("/dashboard/business-buyer");
  });

  it("does not require a role profile for administrator dashboards", () => {
    expect(destinationForUser({ ...user, role: "administrator" }, null)).toBe("/dashboard/administrator");
  });

  it("sends transporters with incomplete profile data to setup and complete profiles to the dashboard", () => {
    const transporter = { ...user, id: "transporter-1", role: "transporter" as const };
    expect(isProfileComplete("transporter", { ...transporterProfile, operating_locations: "" })).toBe(false);
    expect(destinationForUser(transporter, null)).toBe("/onboarding/transporter");
    expect(isProfileComplete("transporter", transporterProfile)).toBe(true);
    expect(destinationForUser(transporter, transporterProfile)).toBe("/dashboard/transporter");
  });
});
