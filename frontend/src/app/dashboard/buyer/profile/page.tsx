import { notFound } from "next/navigation";
import { PageHeading } from "@/components/shared/page-heading";
import { BuyerProfileView } from "@/features/buyer/components/buyer-profile-view";
import { getCurrentUser } from "@/lib/auth/session";

export default async function BuyerProfilePage() {
  const user = await getCurrentUser();
  if (!user || user.role !== "buyer") notFound();
  return <><PageHeading title="Buyer profile" description="Review your account contact details and update your buyer or business profile." /><BuyerProfileView user={user} /></>;
}
