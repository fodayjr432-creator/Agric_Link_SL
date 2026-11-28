import { notFound } from "next/navigation";
import { EmptyState } from "@/components/shared/empty-state";
import { PageHeading } from "@/components/shared/page-heading";
import { FarmerDashboard } from "@/features/farmer/components/farmer-dashboard";
import { BuyerDashboard } from "@/features/buyer/components/buyer-dashboard";
import { TransporterDashboard } from "@/features/transporter/components/transporter-dashboard";
import { isBackendRole, roleLabels } from "@/lib/auth/routing";
import { getAuthContext } from "@/lib/auth/profile-server";
import type { BackendRole } from "@/types/auth";

const content: Record<Exclude<BackendRole, "farmer">, { description: string; emptyTitle: string; emptyDescription: string }> = {
  administrator: {
    description: "Administrative tools will be enabled in Phase 3.4 after the verified admin APIs are connected.",
    emptyTitle: "Administrator portal foundation",
    emptyDescription: "User administration, reports and activity tools are not part of Phase 3.3.",
  },
  buyer: {
    description: "Your buyer profile is complete. Marketplace and order tools will be enabled in Phase 3.6.",
    emptyTitle: "Buyer portal foundation",
    emptyDescription: "The authenticated buyer workspace is ready for the next portal phase.",
  },
  transporter: {
    description: "Review assigned deliveries, track active work and keep your transport availability up to date.",
    emptyTitle: "Transporter dashboard",
    emptyDescription: "Your assigned delivery work will appear here.",
  },
};

export default async function DashboardPage({ params }: { params: Promise<{ role: string }> }) {
  const { role } = await params;
  if (!isBackendRole(role)) notFound();
  if (role === "farmer") {
    return <FarmerDashboard />;
  }
  if (role === "buyer") return <BuyerDashboard />;
  if (role === "transporter") {
    const context = await getAuthContext();
    if (context.status === "authenticated" && context.profile && "vehicle_type" in context.profile) {
      return <TransporterDashboard profile={context.profile} />;
    }
  }
  const page = content[role];

  return <>
    <PageHeading title={`${roleLabels[role]} workspace`} description={page.description} />
    <EmptyState title={page.emptyTitle} description={page.emptyDescription} />
    <p className="mt-6 rounded-xl border border-primary/15 bg-secondary p-4 text-sm leading-6 text-secondary-foreground">Django remains the authority for role, ownership and business permissions. This page is a protected frontend shell only.</p>
  </>;
}
