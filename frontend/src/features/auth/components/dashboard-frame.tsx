"use client";
import type { ReactNode } from "react";
import { PortalShell } from "@/components/layout/portal-shell";
import { LogoutButton } from "./logout-button";
import { portalNavigation } from "@/config/portal-navigation";
import { dashboardPath, roleLabels } from "@/lib/auth/routing";
import type { AuthenticatedUser, BackendRole } from "@/types/auth";

export function DashboardFrame({ user, role, children, workspace }: {
  user: AuthenticatedUser;
  role: BackendRole;
  children: ReactNode;
  workspace?: "business-buyer";
}) {
  const navigationKey = workspace ?? role;
  const navigation = portalNavigation[navigationKey].map((item) => item.label === "Overview"
    ? { ...item, href: navigationKey === "business-buyer" ? "/dashboard/business-buyer" : dashboardPath(role) }
    : item);

  return <PortalShell
    title={`${navigationKey === "business-buyer" ? "Business buyer" : roleLabels[role]} workspace`}
    navigation={navigation}
    headerActions={<div className="flex items-center gap-3">
      <span className="hidden text-sm text-muted-foreground md:inline">{user.full_name || user.username}</span>
      <LogoutButton />
    </div>}
  >
    {children}
  </PortalShell>;
}
