"use client";
import { PageHeading } from "@/components/shared/page-heading";
import { NotificationList } from "@/features/farmer/components/notification-list";

export default function FarmerNotificationsPage() {
  return <>
    <PageHeading title="Notifications" description="Platform notifications sent to your account. Open a notification to mark it as read." />
    <NotificationList />
  </>;
}
