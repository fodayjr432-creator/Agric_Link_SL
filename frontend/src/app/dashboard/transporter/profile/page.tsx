import { notFound } from "next/navigation";
import { TransporterProfilePanel } from "@/features/transporter/components/transporter-profile-panel";
import { getAuthContext } from "@/lib/auth/profile-server";

export default async function TransporterProfilePage() {
  const context = await getAuthContext();
  if (context.status !== "authenticated" || context.user.role !== "transporter" || !context.profile || !("vehicle_type" in context.profile)) notFound();
  return <TransporterProfilePanel profile={context.profile} accountActive={context.user.is_active}/>;
}
