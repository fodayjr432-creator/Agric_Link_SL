import { notFound } from "next/navigation";
import { EmptyState } from "@/components/shared/empty-state";
import { PageHeading } from "@/components/shared/page-heading";
import { isBackendRole, roleLabels } from "@/lib/auth/routing";
import type { BackendRole } from "@/types/auth";

const content: Record<BackendRole, { description: string; emptyTitle: string; emptyDescription: string }> = {
  administrator: {
    description: "Administrative tools will be enabled in Phase 3.4 after the verified admin APIs are connected.",
    emptyTitle: "Administrator portal foundation",
    emptyDescription: "User administration, reports and activity tools are not part of Phase 3.3.",
  },
  farmer: {
    description: "Your farmer profile is complete. Listing and order tools will be enabled in Phase 3.5.",
    emptyTitle: "Farmer portal foundation",
    emptyDescription: "The authenticated farmer workspace is ready for the next portal phase.",
  },
  buyer: {
    description: "Your buyer profile is complete. Marketplace and order tools will be enabled in Phase 3.6.",
    emptyTitle: "Buyer portal foundation",
    emptyDescription: "The authenticated buyer workspace is ready for the next portal phase.",
  },
  transporter: {
    description: "Transporter onboarding is deferred because the backend transporter profile contract is inconsistent.",
    emptyTitle: "Transporter onboarding not available",
    emptyDescription: "No transporter profile was submitted. The backend serializer marks operating locations optional while the service requires them, and zero capacity can pass serializer validation but fail in the service.",
  },
};

export default async function DashboardPage({ params }: { params: Promise<{ role: string }> }) {
  const { role } = await params;
  if (!isBackendRole(role)) notFound();
  const page = content[role];

  return <>
    <PageHeading title={`${roleLabels[role]} workspace`} description={page.description} />
    <EmptyState title={page.emptyTitle} description={page.emptyDescription} />
    <p className="mt-6 rounded-xl border border-primary/15 bg-secondary p-4 text-sm leading-6 text-secondary-foreground">Django remains the authority for role, ownership and business permissions. This page is a protected frontend shell only.</p>
  </>;
}