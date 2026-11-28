"use client";
import type { ReactNode } from "react";
import { PortalShell } from "@/components/layout/portal-shell";
import { LogoutButton } from "./logout-button";
import { portalNavigation } from "@/config/portal-navigation";
import { dashboardPath, roleLabels } from "@/lib/auth/routing";
import type { AuthenticatedUser, BackendRole } from "@/types/auth";

export function DashboardFrame({ user, role, children }: {
  user: AuthenticatedUser;
  role: BackendRole;
  children: ReactNode;
}) {
  const navigation = portalNavigation[role].map((item) => item.label === "Overview"
    ? { ...item, href: dashboardPath(role) }
    : item);

  return <PortalShell
    title={`${roleLabels[role]} workspace`}
    navigation={navigation}
    headerActions={<div className="flex items-center gap-3">
      <span className="hidden text-sm text-muted-foreground md:inline">{user.full_name || user.username}</span>
      <LogoutButton />
    </div>}
  >
    {children}
  </PortalShell>;
}