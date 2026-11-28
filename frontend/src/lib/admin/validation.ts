import { z } from "zod";

export const marketPriceSchema = z.object({
  product_name: z.string().trim().min(1, "Product name is required.").max(255, "Product name is too long."),
  location: z.string().trim().min(1, "Location is required.").max(255, "Location is too long."),
  price_per_unit: z.string().trim().min(1, "Price is required.").refine((value) => {
    const parsed = Number(value);
    return Number.isFinite(parsed) && parsed >= 0;
  }, "Enter a valid non-negative amount."),
});

export const notificationSchema = z.object({
  user_id: z.string().trim().min(1, "Select a user."),
  message: z.string().trim().min(1, "Message is required.").max(1000, "Message is too long."),
  notification_type: z.string().trim().min(1, "Notification type is required.").max(30, "Notification type is too long."),
});

export type MarketPriceForm = z.infer<typeof marketPriceSchema>;
export type NotificationForm = z.infer<typeof notificationSchema>;