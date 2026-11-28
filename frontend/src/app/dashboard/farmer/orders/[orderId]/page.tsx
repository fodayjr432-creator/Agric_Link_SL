import { getCurrentUser } from "@/lib/auth/session";
import { OrderDetailView } from "@/features/farmer/components/order-detail-view";

export default async function FarmerOrderDetailPage({ params }: { params: Promise<{ orderId: string }> }) {
  const { orderId } = await params;
  const user = await getCurrentUser();
  return <OrderDetailView orderId={orderId} currentUserId={user?.id ?? ""} />;
}
