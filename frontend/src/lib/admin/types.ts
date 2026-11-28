import type { BackendRole } from "@/types/auth";

export type AdminUser = {
  id: string;
  username: string;
  email: string;
  role: BackendRole;
  phone: string;
  full_name: string;
  district: string;
  is_active: boolean;
  created_at: string;
  updated_at: string;
};

export type AdminReport = {
  total_registered_farmers: number;
  total_registered_buyers: number;
  total_transporters: number;
  total_active_listings: number;
  total_orders: number;
  completed_orders: number;
  pending_orders: number;
  total_recorded_sales: string;
  total_successful_simulated_payments: number;
  delivery_performance: {
    total_orders: number;
    delivered: number;
    completed: number;
    completion_rate: number;
  };
};

export type ActivityLog = {
  id: string;
  user: string | null;
  action: string;
  entity_type: string;
  entity_id: string;
  created_at: string;
};

export type OrderItem = {
  id: string;
  listing_id: string;
  listing_name: string;
  farmer_id: string;
  quantity: string;
  unit_price: string;
  subtotal: string;
};

export type AdminOrder = {
  id: string;
  order_reference: string;
  buyer_id: string;
  buyer_username: string;
  status: string;
  subtotal: string;
  total_value: string;
  items: OrderItem[];
  created_at: string;
  updated_at: string;
};

export type MarketPrice = {
  id: string;
  product_name: string;
  location: string;
  price_per_unit: string;
  observation_date: string;
  created_at: string;
};

export type AdminNotification = {
  id: string;
  user: string;
  message: string;
  notification_type: string;
  is_read: boolean;
  created_at: string;
};

export type MarketPriceInput = {
  product_name: string;
  location: string;
  price_per_unit: string;
};

export type NotificationInput = {
  user_id: string;
  message: string;
  notification_type: string;
};