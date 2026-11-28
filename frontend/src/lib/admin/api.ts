"use client";
import { browserApiRequest } from "@/lib/api/browser";
import type {
  ActivityLog,
  AdminNotification,
  AdminOrder,
  AdminReport,
  AdminUser,
  MarketPrice,
  MarketPriceInput,
  NotificationInput,
} from "./types";

export const adminApi = {
  reports: () => browserApiRequest<AdminReport>("/reports"),
  activityLogs: () => browserApiRequest<ActivityLog[]>("/activity-logs"),
  users: (role?: string) => browserApiRequest<AdminUser[]>(role ? `/auth/users?role=${encodeURIComponent(role)}` : "/auth/users"),
  deactivateUser: (userId: string) => browserApiRequest<AdminUser>(`/auth/users/${encodeURIComponent(userId)}/deactivate`, { method: "POST" }),
  orders: () => browserApiRequest<AdminOrder[]>("/orders/all"),
  order: (orderId: string) => browserApiRequest<AdminOrder>(`/orders/${encodeURIComponent(orderId)}`),
  marketPrices: () => browserApiRequest<MarketPrice[]>("/market-prices/list"),
  recordMarketPrice: (input: MarketPriceInput) => browserApiRequest<MarketPrice>("/market-prices", {
    method: "POST",
    body: JSON.stringify(input),
  }),
  sendNotification: (input: NotificationInput) => browserApiRequest<AdminNotification>("/notifications/send", {
    method: "POST",
    body: JSON.stringify(input),
  }),
};