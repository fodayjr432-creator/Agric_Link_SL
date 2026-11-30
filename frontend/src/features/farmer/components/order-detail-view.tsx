"use client";
import { useCallback, useEffect, useState } from "react";
import { ArrowLeft, Loader2, RefreshCw } from "lucide-react";
import Link from "next/link";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { PageHeading } from "@/components/shared/page-heading";
import { ErrorState } from "@/components/shared/error-state";
import { StatusBadge } from "@/components/shared/status-badge";
import { OrderItemActions } from "@/features/farmer/components/order-item-actions";
import { farmerApi } from "@/lib/farmer/api";
import { formatDateTime, formatSle } from "@/lib/farmer/format";
import type { FarmerOrder } from "@/lib/farmer/types";

interface OrderDetailViewProps {
  orderId: string;
  currentUserId: string;
}

export function OrderDetailView({ orderId, currentUserId }: OrderDetailViewProps) {
  const [order, setOrder] = useState<FarmerOrder | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  const load = useCallback(async () => {
    try {
      setOrder(await farmerApi.order(orderId));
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

  if (loading) return <div className="space-y-4"><Loader2 aria-hidden="true" className="size-6 animate-spin" /><p className="text-sm text-muted-foreground">Loading order…</p></div>;
  if (error) return <ErrorState title="Unable to load order" description={error} onRetry={() => { setLoading(true); setError(null); void load(); }} />;
  if (!order) return null;

  return <>
    <PageHeading
      title={`Order ${order.order_reference}`}
      description={order.status === "Pending"
        ? "Buyer order containing your produce. Accept or reject each of your items below."
        : "Buyer order containing your produce. This order is no longer awaiting your decision."}
      action={<Button asChild variant="outline"><Link href="/dashboard/farmer/orders"><ArrowLeft aria-hidden="true" className="size-4" />Back to orders</Link></Button>}
    />
    <div className="grid gap-4 md:grid-cols-4">
      <Card><CardHeader><CardTitle>Status</CardTitle></CardHeader><CardContent><StatusBadge status={order.status} /></CardContent></Card>
      <Card><CardHeader><CardTitle>Buyer</CardTitle></CardHeader><CardContent><p className="font-medium">{order.buyer_username}</p><p className="mt-1 font-mono text-xs text-muted-foreground">{order.buyer_id}</p></CardContent></Card>
      <Card><CardHeader><CardTitle>Order total</CardTitle></CardHeader><CardContent><p className="font-semibold">{formatSle(order.total_value)}</p></CardContent></Card>
      <Card><CardHeader><CardTitle>Placed</CardTitle></CardHeader><CardContent><p className="text-sm text-muted-foreground">{formatDateTime(order.created_at)}</p></CardContent></Card>
    </div>
    <Card className="mt-6">
      <CardHeader><CardTitle>Order items</CardTitle></CardHeader>
      <CardContent>
        <div className="space-y-3">
          {order.items.map((item) => {
            const isOwn = item.farmer_id === currentUserId;
            return (
              <div key={item.id} className="flex flex-col sm:flex-row sm:items-start sm:justify-between gap-4 border-b pb-4 last:border-0 last:pb-0">
                <div className="min-w-0 flex-1">
                  <p className="font-medium">{item.listing_name}</p>
                  <p className="text-xs text-muted-foreground">Listing {item.listing_id}</p>
                </div>
                <div className="flex sm:flex-col sm:items-end gap-2">
                  <div className="text-right sm:text-left">
                    <p className="text-sm font-medium text-muted-foreground">Quantity</p>
                    <p className="font-semibold">{item.quantity}</p>
                  </div>
                  <div className="text-right sm:text-left">
                    <p className="text-sm font-medium text-muted-foreground">Unit price</p>
                    <p className="font-semibold">{formatSle(item.unit_price)}</p>
                  </div>
                  <div className="text-right sm:text-left">
                    <p className="text-sm font-medium text-muted-foreground">Subtotal</p>
                    <p className="font-semibold">{formatSle(item.subtotal)}</p>
                  </div>
                </div>
                <div className="mt-3 sm:mt-0">
                  {isOwn ? <OrderItemActions order={order} item={item} onDecision={() => void load()} /> : <span className="text-xs text-muted-foreground">Another farmer&apos;s item</span>}
                </div>
              </div>
            );
          })}
          {order.items.length === 0 && <p className="text-sm text-muted-foreground">This order has no line items.</p>}
        </div>
      </CardContent>
    </Card>
    <Card className="mt-6">
      <CardHeader><CardTitle>Transaction summary</CardTitle><p className="text-sm text-muted-foreground">Amounts come directly from the order record.</p></CardHeader>
      <CardContent className="space-y-2 text-sm">
        <div className="flex justify-between"><span className="text-muted-foreground">Produce subtotal</span><span className="font-medium">{formatSle(order.subtotal)}</span></div>
        <div className="flex justify-between border-t pt-2"><span className="text-muted-foreground">Order total</span><span className="font-semibold">{formatSle(order.total_value)}</span></div>
        <p className="rounded-lg bg-secondary p-3 text-xs leading-5 text-secondary-foreground">A 5% commission, paid by the farmer, applies to successful transactions. The commission amount and your net proceeds are not shown because the backend does not yet calculate or return them. Delivery charges are paid by the buyer and are not part of this summary.</p>
      </CardContent>
    </Card>
    <p className="mt-6 text-sm text-muted-foreground">Created {formatDateTime(order.created_at)} &middot; Updated {formatDateTime(order.updated_at)}</p>
    <Button variant="outline" size="sm" onClick={() => { setLoading(true); setError(null); void load(); }} disabled={loading} className="mt-6">
      {loading ? <Loader2 aria-hidden="true" className="size-3 animate-spin mr-2" /> : <RefreshCw aria-hidden="true" className="size-3" />}Refresh
    </Button>
  </>;
}
