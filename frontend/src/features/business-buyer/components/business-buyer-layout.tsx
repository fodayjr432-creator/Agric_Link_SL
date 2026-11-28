import type { ReactNode } from "react";
import { notFound, redirect } from "next/navigation";
import { AuthShell } from "@/features/auth/components/auth-shell";
import { DashboardFrame } from "@/features/auth/components/dashboard-frame";
import { ErrorState } from "@/components/shared/error-state";
import { getAuthContext } from "@/lib/auth/profile-server";
import { businessBuyerDashboardPath, dashboardPath, isProfileComplete, loginPath, onboardingPath } from "@/lib/auth/routing";

export async function BusinessBuyerLayout({ children }: { children: ReactNode }) {
  const context = await getAuthContext();
  if (context.status === "anonymous") redirect(loginPath());
  if (context.status === "expired") redirect(loginPath("expired"));
  if (context.status === "unavailable") return <AuthShell title="Business workspace unavailable" description="We could not verify your session."><ErrorState title="Session unavailable" description="Please try again later. If the problem continues, sign in again."/></AuthShell>;
  if (context.user.role !== "buyer") redirect(dashboardPath(context.user.role));
  if (!isProfileComplete("buyer", context.profile)) redirect(onboardingPath("buyer"));
  if (!context.profile || !("buyer_type" in context.profile)) notFound();
  if (context.profile.buyer_type !== "business") redirect(dashboardPath("buyer"));
  if (businessBuyerDashboardPath() !== "/dashboard/business-buyer") notFound();
  return <DashboardFrame user={context.user} role="buyer" workspace="business-buyer">{children}</DashboardFrame>;
}
