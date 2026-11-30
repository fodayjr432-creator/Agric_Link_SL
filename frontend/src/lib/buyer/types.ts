import type { BuyerProfile } from "@/types/auth";

export type BuyerOrderItem = {
  id: string;
  listing_id: string;
  listing_name: string;
  farmer_id: string;
  quantity: string;
  unit_price: string;
  subtotal: string;
};

export type BuyerOrder = {
  id: string;
  order_reference: string;
  buyer_id: string;
  buyer_username: string;
  status: string;
  subtotal: string;
  total_value: string;
  items: BuyerOrderItem[];
  created_at: string;
  updated_at: string;
};

export type BuyerPayment = {
  id: string;
  payment_reference: string;
  order_id: string;
  order_reference: string;
  amount: string;
  method: string;
  status: string;
  held: boolean;
  released: boolean;
  confirmed_at: string | null;
  released_at: string | null;
  created_at: string;
  updated_at: string;
};

export type BuyerDelivery = {
  id: string;
  delivery_reference: string;
  order_id: string;
  order_reference: string;
  transporter_id: string | null;
  pickup_location: string;
  destination: string;
  status: string;
  estimated_cost: string;
  confirmed_at: string | null;
  buyer_confirmed_at: string | null;
  created_at: string;
  updated_at: string;
};

export type { BuyerProfile };

export type BuyerNotification = {
  id: string;
  user: string;
  message: string;
  notification_type: string;
  is_read: boolean;
  created_at: string;
};
