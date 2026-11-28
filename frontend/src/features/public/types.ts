export type PublicListing = {
  id: string;
  product_name: string;
  category: string;
  quantity_available: string | number;
  unit: string;
  price_per_unit: string | number;
  description?: string;
  collection_location: string;
  is_active: boolean;
  is_available: boolean;
  created_at?: string;
  farmer?: { username?: string; full_name?: string; district?: string };
};

export type ListingResponse = PublicListing[] | { results: PublicListing[] };

export function normalizeListings(payload: ListingResponse): PublicListing[] {
  return Array.isArray(payload) ? payload : payload.results ?? [];
}

export function formatSLE(value: string | number): string {
  const amount = Number(value);
  if (!Number.isFinite(amount)) return `SLE ${value}`;
  return `SLE ${new Intl.NumberFormat("en-SL", { maximumFractionDigits: 2 }).format(amount)}`;
}
