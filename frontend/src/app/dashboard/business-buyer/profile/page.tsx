import { notFound } from "next/navigation";
import { BusinessBuyerProfile } from "@/features/business-buyer/components/business-buyer-profile";
import { getAuthContext } from "@/lib/auth/profile-server";

export default async function BusinessBuyerProfilePage() {
  const context = await getAuthContext();
  if (context.status !== "authenticated" || context.user.role !== "buyer" || !context.profile || !("buyer_type" in context.profile) || context.profile.buyer_type !== "business") notFound();
  return <BusinessBuyerProfile user={context.user} initialProfile={context.profile}/>;
}
