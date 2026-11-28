import type { AuthenticatedUser, BackendRole, RoleProfile } from "@/types/auth";

export const backendRoles: readonly BackendRole[] = ["administrator", "farmer", "buyer", "transporter"];
export const roleLabels: Record<BackendRole, string> = {
  administrator: "Administrator",
  farmer: "Farmer",
  buyer: "Buyer",
  transporter: "Transporter",
};

export function isBackendRole(value: string): value is BackendRole {
  return (backendRoles as readonly string[]).includes(value);
}

export function dashboardPath(role: BackendRole): string {
  return `/dashboard/${role}`;
}

export function onboardingPath(role: BackendRole): string {
  return `/onboarding/${role}`;
}

export function loginPath(reason?: "expired" | "loggedOut"): string {
  return reason ? `/login?reason=${reason}` : "/login";
}

export function roleProfilePath(role: BackendRole): string | null {
  if (role === "farmer") return "/farmers/profile/me/";
  if (role === "buyer") return "/buyers/profile/me/";
  return null;
}

export function isProfileComplete(role: BackendRole, profile: RoleProfile | null): boolean {
  if (role === "farmer") {
    return profile !== null && "farm_location" in profile && Boolean(profile.farm_location.trim());
  }
  if (role === "buyer") {
    return profile !== null && "buyer_type" in profile
      && (profile.buyer_type === "individual" || (profile.buyer_type === "business" && Boolean(profile.business_name.trim())));
  }
  return false;
}

export function destinationForUser(user: AuthenticatedUser, profile: RoleProfile | null): string {
  if ((user.role === "farmer" || user.role === "buyer") && !isProfileComplete(user.role, profile)) {
    return onboardingPath(user.role);
  }
  return dashboardPath(user.role);
}

export function canAccessRoleDashboard(userRole: BackendRole, routeRole: string): boolean {
  return isBackendRole(routeRole) && userRole === routeRole;
}