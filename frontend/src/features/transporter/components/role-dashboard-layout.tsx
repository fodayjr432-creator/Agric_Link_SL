import type { ReactNode } from "react";
import { notFound, redirect } from "next/navigation";
import { AuthShell } from "@/features/auth/components/auth-shell";
import { DashboardFrame } from "@/features/auth/components/dashboard-frame";
import { ErrorState } from "@/components/shared/error-state";
import { getAuthContext } from "@/lib/auth/profile-server";
import { canAccessRoleDashboard, dashboardPath, isProfileComplete, loginPath, onboardingPath } from "@/lib/auth/routing";

export async function RoleDashboardLayout({ children }: { children: ReactNode }) {
  const context = await getAuthContext();
  if (context.status === "anonymous") redirect(loginPath());
  if (context.status === "expired") redirect(loginPath("expired"));
  if (context.status === "unavailable") return <AuthShell title="Workspace unavailable" description="We could not verify your session."><ErrorState title="Session unavailable" description="Please try again later. If the problem continues, sign in again."/></AuthShell>;
  if (!canAccessRoleDashboard(context.user.role, "transporter")) redirect(dashboardPath(context.user.role));
  if (!isProfileComplete("transporter", context.profile)) redirect(onboardingPath("transporter"));
  if (!context.profile || !("vehicle_type" in context.profile)) notFound();
  return <DashboardFrame user={context.user} role="transporter">{children}</DashboardFrame>;
}
