"use client";
import { useCallback, useEffect, useState } from "react";
import { ClipboardList, Clock, Loader2, Package, Plus, RefreshCw, ShoppingCart, Truck } from "lucide-react";
import { Button } from "@/components/ui/button";
import Link from "next/link";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Skeleton } from "@/components/ui/skeleton";
import { EmptyState } from "@/components/shared/empty-state";
import { ErrorState } from "@/components/shared/error-state";
import { PageHeading } from "@/components/shared/page-heading";
import { farmerApi } from "@/lib/farmer/api";
import type { FarmerListing, FarmerOrder } from "@/lib/farmer/types";
import { FarmerSummaryCard } from "./farmer-summary-card";

type RecentRecord = { title: string; subtitle: string; when: string; icon: React.ElementType };

export function FarmerDashboard() {
  const [listings, setListings] = useState<FarmerListing[]>([]);
  const [orders, setOrders] = useState<FarmerOrder[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  const load = useCallback(async () => {
    try {
      const [nextListings, nextOrders] = await Promise.all([farmerApi.listings(), farmerApi.orders()]);
      setListings(nextListings);
      setOrders(nextOrders);
      setError(null);
    } catch (loadError) {
      setError(loadError instanceof Error ? loadError.message : "Unable to load your dashboard.");
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    const timer = window.setTimeout(() => { void load(); }, 0);
    return () => window.clearTimeout(timer);
  }, [load]);

  const totalListings = listings.length;
  const activeListings = listings.filter((listing) => listing.is_active).length;
  const unavailableListings = listings.filter((listing) => !listing.is_available).length;
  const pendingOrders = orders.filter((order) => order.status === "Pending").length;

  const recent: RecentRecord[] = [
    ...orders.slice().sort((a, b) => b.created_at.localeCompare(a.created_at)).slice(0, 3).map((order) => ({
      title: `Order ${order.order_reference}`,
      subtitle: `from ${order.buyer_username}`,
      when: order.created_at,
      icon: ShoppingCart,
    })),
    ...listings.slice().sort((a, b) => b.created_at.localeCompare(a.created_at)).slice(0, 3).map((listing) => ({
      title: listing.product_name,
      subtitle: `Listing ${listing.is_active ? "active" : "inactive"}`,
      when: listing.created_at,
      icon: Package,
    })),
  ].sort((a, b) => b.when.localeCompare(a.when)).slice(0, 5);

  if (loading) return (
    <div className="grid gap-4 sm:grid-cols-2 xl:grid-cols-3">
      {[0, 1, 2, 3, 4].map((index) => <Skeleton className="h-28 rounded-xl" key={index} />)}
    </div>
  );
  if (error) return <ErrorState title="Unable to load dashboard" description={error} onRetry={() => { setLoading(true); setError(null); void load(); }} />;

  return <>
    <PageHeading
      title="Farmer dashboard"
      description="Manage your produce listings, review buyer orders and keep track of your marketplace activity."
      action={<Button variant="outline" onClick={() => { setLoading(true); setError(null); void load(); }} disabled={loading}>
        {loading ? <Loader2 aria-hidden="true" className="size-4 animate-spin" /> : <RefreshCw aria-hidden="true" className="size-4" />}
        Refresh
      </Button>}
    />
    <div className="grid gap-4 sm:grid-cols-2 xl:grid-cols-3">
      <FarmerSummaryCard label="Total listings" value={totalListings} description="Produce listings on your profile." icon={Package} />
      <FarmerSummaryCard label="Active listings" value={activeListings} description="Listings buyers can currently see." icon={ShoppingCart} />
      <FarmerSummaryCard label="Unavailable listings" value={unavailableListings} description="Inactive or out of stock." icon={Truck} />
      <FarmerSummaryCard label="Pending orders" value={pendingOrders} description="Buyer orders awaiting your decision." icon={Clock} />
    </div>
    <div className="grid gap-6 md:grid-cols-2">
      <Card className="flex-1">
        <CardHeader><CardTitle>Quick actions</CardTitle></CardHeader>
        <CardContent className="space-y-3">
          <Button asChild className="w-full"><Link href="/dashboard/farmer/listings/create"><Plus className="mr-2 size-4" aria-hidden="true" />List a new product</Link></Button>
          <Button asChild className="w-full"><Link href="/dashboard/farmer/listings"><Package className="mr-2 size-4" aria-hidden="true" />Manage my listings</Link></Button>
          <Button asChild className="w-full"><Link href="/dashboard/farmer/orders"><ClipboardList className="mr-2 size-4" aria-hidden="true" />Review orders</Link></Button>
        </CardContent>
      </Card>
      <Card className="flex-1">
        <CardHeader className="flex-row items-start justify-between gap-3"><CardTitle>Recent activity</CardTitle></CardHeader>
        <CardContent>
          {recent.length ? (
            <div className="space-y-3">
              {recent.map((record, index) => (
                <div key={index} className="flex items-start gap-3">
                  <div className="flex size-8 shrink-0 items-center justify-center rounded-lg bg-primary-soft text-primary"><record.icon aria-hidden="true" className="size-4" /></div>
                  <div className="min-w-0">
                    <p className="text-sm font-medium text-foreground">{record.title}</p>
                    <p className="text-xs text-muted-foreground">{record.subtitle}</p>
                  </div>
                </div>
              ))}
            </div>
          ) : (
            <EmptyState title="No recent activity" description="Your orders and listings will appear here as you use the portal." />
          )}
        </CardContent>
      </Card>
    </div>
    <p className="mt-6 rounded-xl border border-primary/15 bg-secondary p-4 text-sm leading-6 text-secondary-foreground">A 5% commission, paid by the farmer, applies to successful transactions. Earnings are not shown because transaction and payment records are not available in this portal yet.</p>
  </>;
}
