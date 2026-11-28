"use client";
import { useCallback, useEffect, useState } from "react";
import Link from "next/link";
import { ArrowLeft, Loader2, RefreshCw } from "lucide-react";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Skeleton } from "@/components/ui/skeleton";
import { DataTable } from "@/components/shared/data-table";
import { ErrorState } from "@/components/shared/error-state";
import { PageHeading } from "@/components/shared/page-heading";
import { StatusBadge } from "@/components/shared/status-badge";
import { adminApi } from "@/lib/admin/api";
import { formatDateTime, formatSle } from "@/lib/admin/format";
import type { AdminOrder } from "@/lib/admin/types";

export function OrderDetailView({ orderId }: { orderId: string }) {
  const [order, setOrder] = useState<AdminOrder | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  const load = useCallback(async () => {
    try {
      setOrder(await adminApi.order(orderId));
      setError(null);
    } catch (loadError) {
      setError(loadError instanceof Error ? loadError.message : "Unable to load this order.");
    } finally {
      setLoading(false);
    }
  }, [orderId]);

  useEffect(() => {
    const timer = window.setTimeout(() => { void load(); }, 0);
    return () => window.clearTimeout(timer);
  }, [load]);

  if (loading) return <div className="space-y-4"><Skeleton className="h-10 w-64" /><Skeleton className="h-40 rounded-xl" /></div>;
  if (error) return <ErrorState title="Unable to load order" description={error} onRetry={() => { setLoading(true); setError(null); void load(); }} />;
  if (!order) return null;

  return <>
    <PageHeading
      title={`Order ${order.order_reference}`}
      description="Read-only administrator monitoring. Order state changes remain with the buyer and farmer."
      action={<div className="flex gap-2">
        <Button asChild variant="outline"><Link href="/dashboard/administrator/orders"><ArrowLeft aria-hidden="true" className="size-4" />Orders</Link></Button>
        <Button variant="outline" onClick={() => { setLoading(true); setError(null); void load(); }} disabled={loading}>
          {loading ? <Loader2 aria-hidden="true" className="size-4 animate-spin" /> : <RefreshCw aria-hidden="true" className="size-4" />}Refresh
        </Button>
      </div>}
    />
    <div className="grid gap-4 md:grid-cols-3">
      <Card><CardHeader><CardTitle>Status</CardTitle></CardHeader><CardContent><StatusBadge status={order.status} /></CardContent></Card>
      <Card><CardHeader><CardTitle>Buyer</CardTitle></CardHeader><CardContent><p className="font-medium">{order.buyer_username}</p><p className="mt-1 font-mono text-xs text-muted-foreground">{order.buyer_id}</p></CardContent></Card>
      <Card><CardHeader><CardTitle>Totals</CardTitle></CardHeader><CardContent><p className="text-sm text-muted-foreground">Subtotal</p><p>{formatSle(order.subtotal)}</p><p className="mt-2 text-sm text-muted-foreground">Total</p><p className="font-semibold">{formatSle(order.total_value)}</p></CardContent></Card>
    </div>
    <Card className="mt-6">
      <CardHeader><CardTitle>Order items</CardTitle></CardHeader>
      <CardContent>
        <DataTable
          rows={order.items}
          rowKey={(item) => item.id}
          emptyTitle="No items"
          emptyDescription="This order has no line items."
          columns={[
            { key: "listing", header: "Listing", render: (item) => <span className="font-medium">{item.listing_name}</span> },
            { key: "farmer", header: "Farmer ID", render: (item) => <span className="font-mono text-xs text-muted-foreground">{item.farmer_id}</span> },
            { key: "quantity", header: "Quantity", render: (item) => item.quantity },
            { key: "unit_price", header: "Unit price", render: (item) => formatSle(item.unit_price) },
            { key: "subtotal", header: "Subtotal", render: (item) => formatSle(item.subtotal) },
          ]}
        />
      </CardContent>
    </Card>
    <p className="mt-6 text-sm text-muted-foreground">Created {formatDateTime(order.created_at)} · Updated {formatDateTime(order.updated_at)}</p>
  </>;
}