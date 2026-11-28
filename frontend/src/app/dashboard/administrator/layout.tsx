import type { ReactNode } from "react";
import { redirect } from "next/navigation";
import { AuthShell } from "@/features/auth/components/auth-shell";
import { DashboardFrame } from "@/features/auth/components/dashboard-frame";
import { ErrorState } from "@/components/shared/error-state";
import { getAuthContext } from "@/lib/auth/profile-server";
import { dashboardPath, loginPath } from "@/lib/auth/routing";

export default async function AdministratorLayout({ children }: { children: ReactNode }) {
  const context = await getAuthContext();
  if (context.status === "anonymous") redirect(loginPath());
  if (context.status === "expired") redirect(loginPath("expired"));
  if (context.status === "unavailable") {
    return <AuthShell title="Administrator workspace unavailable" description="We could not verify your session.">
      <ErrorState title="Session unavailable" description="Please try again later. If the problem continues, sign in again." />
    </AuthShell>;
  }
  if (context.user.role !== "administrator") redirect(dashboardPath(context.user.role));

  return <DashboardFrame user={context.user} role="administrator">{children}</DashboardFrame>;
}