"use client";
import { useCallback, useEffect, useState } from "react";
import { Plus, Loader2, RefreshCw } from "lucide-react";
import Link from "next/link";
import { Button } from "@/components/ui/button";
import { PageHeading } from "@/components/shared/page-heading";
import { EmptyState } from "@/components/shared/empty-state";
import { ErrorState } from "@/components/shared/error-state";
import { ListingTable } from "@/features/farmer/components/listing-table";
import { farmerApi } from "@/lib/farmer/api";
import type { FarmerListing } from "@/lib/farmer/types";

export default function FarmerListingsPage() {
  const [listings, setListings] = useState<FarmerListing[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  const load = useCallback(async () => {
    try {
      setListings(await farmerApi.listings());
      setError(null);
    } catch (loadError) {
      setError(loadError instanceof Error ? loadError.message : "Unable to load your listings.");
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    const timer = window.setTimeout(() => { void load(); }, 0);
    return () => window.clearTimeout(timer);
  }, [load]);

  async function handleToggle(listing: FarmerListing) {
    const active = !listing.is_active;
    if (listing.is_active && !window.confirm("Deactivate this listing? Buyers will no longer be able to see it.")) return;
    try {
      if (active) await farmerApi.updateListing(listing.id, { is_active: true });
      else await farmerApi.deactivateListing(listing.id);
      setListings((current) => current.map((item) => item.id === listing.id
        ? { ...item, is_active: active, is_available: active && Number(item.quantity_available) > 0 }
        : item));
    } catch (error) {
      setError(error instanceof Error ? error.message : "Unable to deactivate this listing.");
    }
  }

  if (loading) return <div className="space-y-4"><Loader2 aria-hidden="true" className="size-6 animate-spin" /><p className="text-sm text-muted-foreground">Loading your listings…</p></div>;
  if (error) return <ErrorState title="Unable to load listings" description={error} onRetry={() => { setLoading(true); setError(null); void load(); }} />;

  return <>
    <PageHeading
      title="My listings"
      description="Your produce listings on AgriLink SL. Deactivate a listing when you no longer have stock to offer."
      action={<Button asChild className="flex items-center gap-2"><Link href="/dashboard/farmer/listings/create"><Plus aria-hidden="true" className="size-4" />List a new product</Link></Button>}
    />
    {listings.length ? (
      <div className="w-full"><ListingTable listings={listings} onToggle={(listing) => void handleToggle(listing)} /></div>
    ) : (
      <EmptyState title="No listings yet" description="Create your first produce listing so buyers can discover and order from your farm." action={<Button className="mt-5" asChild><Link href="/dashboard/farmer/listings/create"><Plus aria-hidden="true" className="mr-2 size-4" />Create listing</Link></Button>} />
    )}
    <Button variant="outline" size="sm" onClick={() => { setLoading(true); setError(null); void load(); }} disabled={loading} className="mt-6">
      {loading ? <Loader2 aria-hidden="true" className="size-3 animate-spin mr-2" /> : <RefreshCw aria-hidden="true" className="size-3" />}Refresh
    </Button>
  </>;
}
