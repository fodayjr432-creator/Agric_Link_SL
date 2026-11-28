import type { ReactNode } from "react";
import { notFound, redirect } from "next/navigation";
import { AuthShell } from "@/features/auth/components/auth-shell";
import { DashboardFrame } from "@/features/auth/components/dashboard-frame";
import { ErrorState } from "@/components/shared/error-state";
import { getAuthContext } from "@/lib/auth/profile-server";
import {
  canAccessRoleDashboard,
  dashboardPath,
  isBackendRole,
  isProfileComplete,
  loginPath,
  onboardingPath,
} from "@/lib/auth/routing";

export default async function RoleDashboardLayout({ children, params }: {
  children: ReactNode;
  params: Promise<{ role: string }>;
}) {
  const { role } = await params;
  const context = await getAuthContext();
  if (context.status === "anonymous") redirect(loginPath());
  if (context.status === "expired") redirect(loginPath("expired"));
  if (context.status === "unavailable") {
    return <AuthShell title="Workspace unavailable" description="We could not verify your session.">
      <ErrorState title="Session unavailable" description="Please try again later. If the problem continues, sign in again." />
    </AuthShell>;
  }
  if (!isBackendRole(role)) notFound();
  if (!canAccessRoleDashboard(context.user.role, role)) redirect(dashboardPath(context.user.role));
  if (role === "buyer" && context.profile && "buyer_type" in context.profile && context.profile.buyer_type === "business") {
    redirect("/dashboard/business-buyer");
  }
  if ((role === "farmer" || role === "buyer" || role === "transporter") && !isProfileComplete(role, context.profile)) {
    redirect(onboardingPath(role));
  }

  return <DashboardFrame user={context.user} role={role}>{children}</DashboardFrame>;
}
