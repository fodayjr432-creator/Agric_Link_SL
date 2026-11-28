import { browserApiRequest } from "@/lib/api/browser";
import type { TransporterProfile } from "@/types/auth";
import type { DeliveryAction, TransporterDelivery, TransporterNotification } from "./types";

export const transporterApi = {
  profile: () => browserApiRequest<TransporterProfile>("/transporters/profile/me"),
  createProfile: (body: { vehicle_type: string; vehicle_capacity_kg: number; operating_locations: string }) =>
    browserApiRequest<TransporterProfile>("/transporters/profile", { method: "POST", body: JSON.stringify(body) }),
  updateAvailability: (status: "available" | "unavailable" | "busy") =>
    browserApiRequest<TransporterProfile>("/transporters/availability", { method: "PATCH", body: JSON.stringify({ status }) }),
  deliveries: (transporterId: string) =>
    browserApiRequest<TransporterDelivery[]>(`/deliveries/transporter/${encodeURIComponent(transporterId)}`),
  delivery: (id: string) => browserApiRequest<TransporterDelivery>(`/deliveries/${encodeURIComponent(id)}`),
  updateDelivery: (id: string, action: DeliveryAction) =>
    browserApiRequest<TransporterDelivery>(`/deliveries/${encodeURIComponent(id)}/${action}`, { method: "POST" }),
  notifications: () => browserApiRequest<TransporterNotification[]>("/notifications"),
  markNotificationRead: (id: string) =>
    browserApiRequest<TransporterNotification>(`/notifications/${encodeURIComponent(id)}/read`, { method: "PATCH" }),
};
