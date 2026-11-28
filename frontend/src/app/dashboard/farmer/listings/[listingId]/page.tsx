"use client";
import { useCallback, useEffect, useState } from "react";
import Link from "next/link";
import { useParams } from "next/navigation";
import { ArrowLeft, Loader2, RefreshCw } from "lucide-react";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { PageHeading } from "@/components/shared/page-heading";
import { ErrorState } from "@/components/shared/error-state";
import { StatusBadge } from "@/components/shared/status-badge";
import { ProductForm } from "@/features/farmer/components/product-form";
import { farmerApi } from "@/lib/farmer/api";
import { formatDateTime, formatQuantity, formatSle } from "@/lib/farmer/format";
import type { FarmerListing } from "@/lib/farmer/types";
import type { ProductListingForm } from "@/lib/farmer/validation";

export default function FarmerListingDetailPage() {
  const { listingId } = useParams<{ listingId: string }>();
  const [listing, setListing] = useState<FarmerListing | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [editing, setEditing] = useState(false);

  const load = useCallback(async () => {
    try {
      setListing(await farmerApi.listing(listingId));
      setError(null);
    } catch (loadError) {
      setError(loadError instanceof Error ? loadError.message : "Unable to load this listing.");
    } finally {
      setLoading(false);
    }
  }, [listingId]);

  useEffect(() => {
    const timer = window.setTimeout(() => { void load(); }, 0);
    return () => window.clearTimeout(timer);
  }, [load]);

  if (loading) return <div className="space-y-4"><Loader2 aria-hidden="true" className="size-6 animate-spin" /><p className="text-sm text-muted-foreground">Loading listing…</p></div>;
  if (error) return <ErrorState title="Unable to load listing" description={error} onRetry={() => { setLoading(true); setError(null); void load(); }} />;
  if (!listing) return null;

  const formDefaults: ProductListingForm & { id: string } = {
    id: listing.id,
    product_name: listing.product_name,
    category: listing.category as ProductListingForm["category"],
    quantity_available: String(listing.quantity_available),
    unit: listing.unit as ProductListingForm["unit"],
    price_per_unit: String(listing.price_per_unit),
    description: listing.description,
    collection_location: listing.collection_location,
  };

  return <>
    <PageHeading
      title={listing.product_name}
      description="Review your listing details or edit them below. Deactivating hides the listing from buyers."
      action={<div className="flex gap-2">
        <Button asChild variant="outline"><Link href="/dashboard/farmer/listings"><ArrowLeft aria-hidden="true" className="size-4" />Back to listings</Link></Button>
        <Button type="button" variant={editing ? "outline" : "default"} onClick={() => setEditing((current) => !current)}>
          {editing ? "Cancel edit" : "Edit listing"}
        </Button>
      </div>}
    />
    <div className="grid gap-4 md:grid-cols-4">
      <Card><CardHeader><CardTitle>Status</CardTitle></CardHeader><CardContent><StatusBadge status={listing.is_available ? "Available" : listing.is_active ? "Inactive" : "Unavailable"} /></CardContent></Card>
      <Card><CardHeader><CardTitle>Quantity</CardTitle></CardHeader><CardContent><p className="font-semibold">{formatQuantity(listing.quantity_available, listing.unit)}</p></CardContent></Card>
      <Card><CardHeader><CardTitle>Price per unit</CardTitle></CardHeader><CardContent><p className="font-semibold">{formatSle(listing.price_per_unit)}</p></CardContent></Card>
      <Card><CardHeader><CardTitle>Created</CardTitle></CardHeader><CardContent><p className="text-sm text-muted-foreground">{formatDateTime(listing.created_at)}</p></CardContent></Card>
    </div>
    <Card className="mt-6">
      <CardHeader><CardTitle>Details</CardTitle></CardHeader>
      <CardContent className="space-y-3">
        <div className="grid gap-2 sm:grid-cols-2">
          <div><p className="text-xs font-semibold text-muted-foreground">Category</p><p className="text-sm">{listing.category}</p></div>
          <div><p className="text-xs font-semibold text-muted-foreground">Unit</p><p className="text-sm">{listing.unit}</p></div>
          <div><p className="text-xs font-semibold text-muted-foreground">Collection location</p><p className="text-sm">{listing.collection_location}</p></div>
          <div className="col-span-2"><p className="text-xs font-semibold text-muted-foreground">Description</p><p className="text-sm whitespace-pre-wrap break-words">{listing.description}</p></div>
        </div>
      </CardContent>
    </Card>
    {editing && (
      <div className="mt-6 max-w-xl">
        <ProductForm mode="edit" listing={formDefaults} onSuccess={() => { setEditing(false); void load(); }} />
      </div>
    )}
    <Button variant="outline" size="sm" onClick={() => { setLoading(true); setError(null); void load(); }} disabled={loading} className="mt-6">
      {loading ? <Loader2 aria-hidden="true" className="size-3 animate-spin mr-2" /> : <RefreshCw aria-hidden="true" className="size-3" />}Refresh
    </Button>
  </>;
}
