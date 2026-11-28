import { notFound } from "next/navigation";
import { BusinessBuyerDashboard } from "@/features/business-buyer/components/business-buyer-dashboard";
import { getAuthContext } from "@/lib/auth/profile-server";

export default async function BusinessBuyerHomePage() {
  const context = await getAuthContext();
  if (context.status !== "authenticated" || context.user.role !== "buyer" || !context.profile || !("buyer_type" in context.profile) || context.profile.buyer_type !== "business") notFound();
  return <BusinessBuyerDashboard profile={context.profile}/>;
}
