import { notFound } from "next/navigation";
import { DeliveryWorkspace } from "@/features/transporter/components/delivery-workspace";
import { getAuthContext } from "@/lib/auth/profile-server";

export default async function TransporterHistoryPage() {
  const context = await getAuthContext();
  if (context.status !== "authenticated" || context.user.role !== "transporter" || !context.profile || !("vehicle_type" in context.profile)) notFound();
  return <DeliveryWorkspace transporterId={context.user.id} mode="history"/>;
}
