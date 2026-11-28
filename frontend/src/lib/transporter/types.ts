export type TransporterDelivery = {
  id: string;
  delivery_reference: string;
  order_id: string;
  order_reference: string;
  transporter_id: string | null;
  pickup_location: string;
  destination: string;
  status: "Pending Assignment" | "Assigned" | "Pickup Scheduled" | "Collected" | "In Transit" | "Delivered" | "Failed" | "Cancelled";
  estimated_cost: string | number;
  confirmed_at: string | null;
  buyer_confirmed_at: string | null;
  created_at: string;
  updated_at: string;
};

export type TransporterNotification = {
  id: string;
  user: string;
  message: string;
  notification_type: string;
  is_read: boolean;
  created_at: string;
};

export type DeliveryAction = "pickup" | "collected" | "in-transit" | "delivered" | "failed" | "cancel";
