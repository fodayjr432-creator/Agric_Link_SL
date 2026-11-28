export type FarmerListing = {
  id: string;
  farmer_id: string;
  farmer_username: string;
  product_name: string;
  category: string;
  quantity_available: string | number;
  unit: string;
  price_per_unit: string | number;
  description: string;
  collection_location: string;
  is_active: boolean;
  is_available: boolean;
  created_at: string;
  updated_at?: string;
};

export type FarmerOrderItem = {
  id: string;
  listing_id: string;
  listing_name: string;
  farmer_id: string;
  quantity: string;
  unit_price: string;
  subtotal: string;
};

export type FarmerOrder = {
  id: string;
  order_reference: string;
  buyer_id: string;
  buyer_username: string;
  status: string;
  subtotal: string;
  total_value: string;
  items: FarmerOrderItem[];
  created_at: string;
  updated_at: string;
};

export type FarmerNotification = {
  id: string;
  user: string;
  message: string;
  notification_type: string;
  is_read: boolean;
  created_at: string;
};

export const PRODUCT_CATEGORIES = [
  "Grains", "Tubers", "Vegetables", "Fruits", "Legumes", "Livestock",
  "Poultry", "Fish", "Oil Palm", "Cocoa", "Coffee", "Other",
] as const;

export const MEASUREMENT_UNITS = ["bags", "kilograms", "tonnes", "crates"] as const;

export type ProductCategory = (typeof PRODUCT_CATEGORIES)[number];
export type MeasurementUnit = (typeof MEASUREMENT_UNITS)[number];

export function isListingActive(listing: FarmerListing): boolean {
  return Boolean(listing.is_active);
}

export function isListingAvailable(listing: FarmerListing): boolean {
  return Boolean(listing.is_active && listing.is_available && Number(listing.quantity_available) > 0);
}

export function orderIsActionable(order: FarmerOrder): boolean {
  return order.status === "Pending";
}
