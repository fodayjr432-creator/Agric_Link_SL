import type { ReactNode } from "react";
import { RoleDashboardLayout } from "@/features/transporter/components/role-dashboard-layout";

export default function TransporterLayout({ children }: { children: ReactNode }) {
  return <RoleDashboardLayout>{children}</RoleDashboardLayout>;
}
