import { OrderDetailView } from "@/features/admin/components/order-detail-view";

export default async function AdministratorOrderPage({ params }: {
  params: Promise<{ orderId: string }>;
}) {
  const { orderId } = await params;
  return <OrderDetailView orderId={orderId} />;
}