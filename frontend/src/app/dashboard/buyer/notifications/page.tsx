import { PageHeading } from "@/components/shared/page-heading";
import { NotificationList } from "@/features/farmer/components/notification-list";

export default function BuyerNotificationsPage() {
  return <><PageHeading title="Notifications" description="Platform notifications sent to your account. Mark unread items as read." /><NotificationList /></>;
}
