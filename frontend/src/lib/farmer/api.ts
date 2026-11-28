import { browserApiRequest } from "@/lib/api/browser";
import type { FarmerListing, FarmerOrder, FarmerNotification } from "./types";
import type { ProductListingForm } from "./validation";

export const farmerApi = {
  listings: () => browserApiRequest<FarmerListing[]>("/products/listings/mine"),
  listing: (id: string) =>
    browserApiRequest<FarmerListing>(`/products/listings/${encodeURIComponent(id)}`),
  createListing: (body: ProductListingForm) =>
    browserApiRequest<FarmerListing>("/products/listings", {
      method: "POST",
      body: JSON.stringify(body),
    }),
  updateListing: (id: string, body: Partial<ProductListingForm> & { is_active?: boolean }) =>
    browserApiRequest<FarmerListing>(`/products/listings/${encodeURIComponent(id)}`, {
      method: "PATCH",
      body: JSON.stringify(body),
    }),
  deactivateListing: (id: string) =>
    browserApiRequest<void>(`/products/listings/${encodeURIComponent(id)}`, {
      method: "DELETE",
    }),
  orders: () => browserApiRequest<FarmerOrder[]>("/orders/farmer"),
  order: (id: string) =>
    browserApiRequest<FarmerOrder>(`/orders/${encodeURIComponent(id)}`),
  acceptOrderItem: (orderId: string, itemId: string) =>
    browserApiRequest<FarmerOrder>(
      `/orders/${encodeURIComponent(orderId)}/items/${encodeURIComponent(itemId)}/accept`,
      { method: "POST" },
    ),
  rejectOrderItem: (orderId: string, itemId: string) =>
    browserApiRequest<FarmerOrder>(
      `/orders/${encodeURIComponent(orderId)}/items/${encodeURIComponent(itemId)}/reject`,
      { method: "POST" },
    ),
  notifications: () => browserApiRequest<FarmerNotification[]>("/notifications"),
  markNotificationRead: (id: string) =>
    browserApiRequest<FarmerNotification>(
      `/notifications/${encodeURIComponent(id)}/read`,
      { method: "PATCH" },
    ),
};
