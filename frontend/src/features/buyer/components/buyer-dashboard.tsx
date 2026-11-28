"use client";
import Link from "next/link";
import { useCallback, useEffect, useState } from "react";
import { ArrowRight, ClipboardList, Clock3, PackageSearch, ShoppingBag } from "lucide-react";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { EmptyState } from "@/components/shared/empty-state";
import { ErrorState } from "@/components/shared/error-state";
import { PageHeading } from "@/components/shared/page-heading";
import { StatusBadge } from "@/components/shared/status-badge";
import { buyerApi } from "@/lib/buyer/api";
import type { BuyerOrder } from "@/lib/buyer/types";
import { formatSle, formatDateTime } from "@/lib/farmer/format";

export function BuyerDashboard() {
  const [orders, setOrders] = useState<BuyerOrder[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const load = useCallback(async () => {
    try { setOrders(await buyerApi.orders()); setError(null); }
    catch (cause) { setError(cause instanceof Error ? cause.message : "Unable to load your buyer overview."); }
    finally { setLoading(false); }
  }, []);
  useEffect(() => { const timer = window.setTimeout(() => void load(), 0); return () => window.clearTimeout(timer); }, [load]);
  if (loading) return <div className="grid gap-4 sm:grid-cols-2 xl:grid-cols-4">{[0, 1, 2, 3].map((n) => <div key={n} className="h-28 animate-pulse rounded-xl border bg-white" />)}</div>;
  if (error) return <ErrorState title="Buyer overview unavailable" description={error} onRetry={() => { setLoading(true); void load(); }} />;

  const pending = orders.filter((order) => ["Pending", "Accepted", "Payment Pending"].includes(order.status)).length;
  const completed = orders.filter((order) => order.status === "Completed").length;
  const active = orders.filter((order) => !["Completed", "Cancelled", "Rejected"].includes(order.status)).length;
  const latest = orders.slice(0, 5);
  const stats = [
    { label: "All orders", value: orders.length, icon: ClipboardList },
    { label: "In progress", value: active, icon: ShoppingBag },
    { label: "Open orders", value: pending, icon: Clock3 },
    { label: "Completed", value: completed, icon: PackageSearch },
  ];
  return <>
    <PageHeading title="Buyer overview" description="Track your produce orders and discover current listings from Sierra Leonean farmers." action={<Button asChild><Link href="/marketplace"><PackageSearch aria-hidden="true" />Browse produce</Link></Button>} />
    <div className="grid gap-4 sm:grid-cols-2 xl:grid-cols-4">
      {stats.map(({ label, value, icon: Icon }) => <Card key={label} size="sm"><CardHeader className="flex-row items-center justify-between"><div><p className="text-sm text-muted-foreground">{label}</p><CardTitle className="mt-1 text-2xl">{value}</CardTitle></div><Icon aria-hidden="true" className="size-5 text-primary" /></CardHeader></Card>)}
    </div>
    <div className="mt-6 grid gap-6 lg:grid-cols-[minmax(0,1.4fr)_minmax(260px,.8fr)]">
      <Card><CardHeader className="flex-row items-center justify-between"><div><CardTitle>Recent orders</CardTitle><p className="mt-1 text-sm text-muted-foreground">Latest activity from your order history.</p></div><Button asChild size="sm" variant="outline"><Link href="/dashboard/buyer/orders">All orders<ArrowRight aria-hidden="true" /></Link></Button></CardHeader><CardContent>
        {latest.length ? <div className="divide-y">{latest.map((order) => <Link key={order.id} href={`/dashboard/buyer/orders/${order.id}`} className="flex flex-wrap items-center justify-between gap-3 py-3 first:pt-0 last:pb-0"><div><p className="font-medium">{order.order_reference}</p><p className="text-xs text-muted-foreground">{formatDateTime(order.created_at)}</p></div><div className="flex items-center gap-3"><StatusBadge status={order.status === "Paid" ? "Payment state recorded" : order.status} /><span className="text-sm font-semibold">{formatSle(order.total_value)}</span></div></Link>)}</div> : <EmptyState title="No orders yet" description="When you order produce from the marketplace, it will appear here." />}
      </CardContent></Card>
      <Card><CardHeader><CardTitle>Get started</CardTitle><p className="text-sm text-muted-foreground">Find produce and manage your buyer account.</p></CardHeader><CardContent className="space-y-3"><Button asChild variant="secondary" className="w-full justify-start"><Link href="/marketplace"><PackageSearch aria-hidden="true" />Explore marketplace</Link></Button><Button asChild variant="outline" className="w-full justify-start"><Link href="/dashboard/buyer/profile"><ShoppingBag aria-hidden="true" />Review buyer profile</Link></Button><p className="rounded-lg bg-secondary p-3 text-xs leading-5 text-secondary-foreground">Payments currently use an explicitly labelled backend simulation. No real payment provider is connected.</p></CardContent></Card>
    </div>
  </>;
}
