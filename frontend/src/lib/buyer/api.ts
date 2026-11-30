import { browserApiRequest } from "@/lib/api/browser";
import type { BuyerDelivery, BuyerNotification, BuyerOrder, BuyerPayment, BuyerProfile } from "./types";

export const buyerApi = {
  profile: () => browserApiRequest<BuyerProfile>("buyers/profile/me"),
  updateProfile: (body: { buyer_type: BuyerProfile["buyer_type"]; business_name?: string }) =>
    browserApiRequest<BuyerProfile>("buyers/profile/me", { method: "PATCH", body: JSON.stringify(body) }),
  orders: () => browserApiRequest<BuyerOrder[]>("orders/mine"),
  order: (id: string) => browserApiRequest<BuyerOrder>(`orders/${encodeURIComponent(id)}`),
  createOrder: (listingId: string, quantity: number) =>
    browserApiRequest<BuyerOrder>("orders", { method: "POST", body: JSON.stringify({ items: [{ listing_id: listingId, quantity }] }) }),
  cancelOrder: (id: string) =>
    browserApiRequest<BuyerOrder>(`orders/${encodeURIComponent(id)}/cancel`, { method: "POST" }),
  payments: (orderId: string) => browserApiRequest<BuyerPayment[]>(`payments/order/${encodeURIComponent(orderId)}`),
  initiatePayment: (orderId: string, amount: string) =>
    browserApiRequest<BuyerPayment>("payments", { method: "POST", body: JSON.stringify({ order_id: orderId, amount, method: "Simulation only" }) }),
  simulatePayment: (paymentId: string, success: boolean) =>
    browserApiRequest<BuyerPayment>(`payments/${encodeURIComponent(paymentId)}/simulate`, { method: "POST", body: JSON.stringify({ success }) }),
  deliveries: (orderId: string) => browserApiRequest<BuyerDelivery[]>(`deliveries/order/${encodeURIComponent(orderId)}`),
  requestDelivery: (input: Pick<BuyerDelivery, "order_id" | "pickup_location" | "destination" | "estimated_cost">) =>
    browserApiRequest<BuyerDelivery>("deliveries", { method: "POST", body: JSON.stringify(input) }),
  confirmDelivery: (deliveryId: string) =>
    browserApiRequest<BuyerDelivery>(`deliveries/${encodeURIComponent(deliveryId)}/confirm`, { method: "POST" }),
  notifications: () => browserApiRequest<BuyerNotification[]>("/notifications"),
  markNotificationRead: (id: string) =>
    browserApiRequest<BuyerNotification>(`/notifications/${encodeURIComponent(id)}/read`, { method: "PATCH" }),
};
