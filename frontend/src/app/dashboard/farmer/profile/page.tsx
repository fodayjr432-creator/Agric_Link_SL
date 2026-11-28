import { notFound } from "next/navigation";
import { getCurrentUser } from "@/lib/auth/session";
import { ProfileView } from "@/features/farmer/components/profile-view";
import { PageHeading } from "@/components/shared/page-heading";

export default async function FarmerProfilePage() {
  const user = await getCurrentUser();
  if (!user || user.role !== "farmer") notFound();
  return <><PageHeading title="Farm profile" description="Manage your account and the farm details buyers use to understand where your produce is grown." /><ProfileView user={user} /></>;
}
