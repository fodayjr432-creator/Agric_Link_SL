import { notFound } from "next/navigation";
import { PageHeading } from "@/components/shared/page-heading";
import { BusinessBuyerNotificationList } from "@/features/business-buyer/components/business-buyer-notification-list";
import { getAuthContext } from "@/lib/auth/profile-server";

export default async function BusinessBuyerNotificationsPage() {
  const context = await getAuthContext();
  if (context.status !== "authenticated" || context.user.role !== "buyer" || !context.profile || !("buyer_type" in context.profile) || context.profile.buyer_type !== "business") notFound();
  return <><PageHeading title="Notifications" description="Platform notifications sent to your business buyer account. Mark unread items as read." /><BusinessBuyerNotificationList /></>;
}