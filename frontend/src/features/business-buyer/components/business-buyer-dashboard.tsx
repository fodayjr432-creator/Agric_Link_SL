"use client";

import { useCallback, useEffect, useState } from "react";
import Link from "next/link";
import { ArrowRight, ClipboardList, Clock3, PackageSearch, ShoppingBag } from "lucide-react";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { EmptyState } from "@/components/shared/empty-state";
import { ErrorState } from "@/components/shared/error-state";
import { PageHeading } from "@/components/shared/page-heading";
import { StatusBadge } from "@/components/shared/status-badge";
import { buyerApi } from "@/lib/buyer/api";
import type { BuyerOrder } from "@/lib/buyer/types";
import type { BuyerProfile } from "@/types/auth";
import { formatDateTime, formatSle } from "@/lib/farmer/format";
import { browserApiRequest } from "@/lib/api/browser";
import type { ListingResponse } from "@/features/public/types";
import { normalizeListings } from "@/features/public/types";

export function BusinessBuyerDashboard({ profile }: { profile: BuyerProfile }) {
  const [orders, setOrders] = useState<BuyerOrder[]>([]);
  const [availableListings, setAvailableListings] = useState<number | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const load = useCallback(async () => {
    try {
      const [nextOrders, listings] = await Promise.all([
        buyerApi.orders(),
        browserApiRequest<ListingResponse>("marketplace/listings").catch(() => null),
      ]);
      setOrders(nextOrders);
      setAvailableListings(listings ? normalizeListings(listings).filter((item) => item.is_active && item.is_available && Number(item.quantity_available) > 0).length : null);
      setError(null);
    } catch (cause) { setError(cause instanceof Error ? cause.message : "Unable to load your business overview."); }
    finally { setLoading(false); }
  }, []);
  useEffect(() => { const timer = window.setTimeout(() => void load(), 0); return () => window.clearTimeout(timer); }, [load]);
  if (loading) return <div className="grid gap-4 sm:grid-cols-2 xl:grid-cols-4">{[0,1,2,3].map((index) => <div key={index} className="h-28 animate-pulse rounded-xl border bg-white"/>)}</div>;
  if (error) return <ErrorState title="Business overview unavailable" description={error} onRetry={() => { setLoading(true); void load(); }}/>;
  const pending = orders.filter((order) => ["Pending", "Accepted", "Payment Pending"].includes(order.status)).length;
  const completed = orders.filter((order) => order.status === "Completed").length;
  const stats = [
    { label: "Total orders", value: orders.length, icon: ClipboardList },
    { label: "Pending orders", value: pending, icon: Clock3 },
    { label: "Completed orders", value: completed, icon: PackageSearch },
    { label: "Available listings", value: availableListings === null ? "—" : availableListings, icon: ShoppingBag },
  ];
  const recent = orders.slice(0, 5);
  return <>
    <PageHeading title={profile.business_name} description="Business purchasing overview · manage produce orders and explore current farmer listings." action={<Button asChild><Link href="/marketplace"><PackageSearch aria-hidden="true"/>Browse marketplace</Link></Button>}/>
    <div className="grid gap-4 sm:grid-cols-2 xl:grid-cols-4">{stats.map(({ label, value, icon: Icon }) => <Card key={label} size="sm"><CardHeader className="flex-row items-center justify-between"><div><p className="text-sm text-muted-foreground">{label}</p><CardTitle className="mt-1 text-2xl">{value}</CardTitle></div><Icon aria-hidden="true" className="size-5 text-primary"/></CardHeader></Card>)}</div>
    <div className="mt-6 grid gap-6 lg:grid-cols-[minmax(0,1.4fr)_minmax(260px,.8fr)]">
      <Card><CardHeader className="flex-row items-center justify-between"><div><CardTitle>Recent business orders</CardTitle><p className="mt-1 text-sm text-muted-foreground">Latest orders from your buyer account.</p></div><Button asChild size="sm" variant="outline"><Link href="/dashboard/business-buyer/orders">All orders <ArrowRight aria-hidden="true"/></Link></Button></CardHeader><CardContent>{recent.length ? <div className="divide-y">{recent.map((order) => <Link key={order.id} href={`/dashboard/business-buyer/orders/${order.id}`} className="flex flex-wrap items-center justify-between gap-3 py-3 first:pt-0 last:pb-0"><div><p className="font-medium">{order.order_reference}</p><p className="text-xs text-muted-foreground">{formatDateTime(order.created_at)} · {order.items.length} items</p></div><div className="flex items-center gap-3"><StatusBadge status={order.status === "Paid" ? "Payment state recorded" : order.status}/><span className="text-sm font-semibold">{formatSle(order.total_value)}</span></div></Link>)}</div> : <EmptyState title="No business orders yet" description="Orders placed through the marketplace will appear here."/>}</CardContent></Card>
      <Card><CardHeader><CardTitle>Purchasing workspace</CardTitle><p className="text-sm text-muted-foreground">Tools supported by your current business buyer profile.</p></CardHeader><CardContent className="space-y-3"><Button asChild variant="secondary" className="w-full justify-start"><Link href="/marketplace"><PackageSearch aria-hidden="true"/>Search current produce</Link></Button><Button asChild variant="outline" className="w-full justify-start"><Link href="/dashboard/business-buyer/profile"><ShoppingBag aria-hidden="true"/>Business profile</Link></Button><p className="rounded-lg bg-secondary p-3 text-xs leading-5 text-secondary-foreground">Orders use the standard buyer API. Payment actions remain simulations; no real provider is connected.</p></CardContent></Card>
    </div>
  </>;
}
