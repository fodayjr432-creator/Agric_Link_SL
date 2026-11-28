"use client";
import Link from "next/link";
import { useCallback, useEffect, useState } from "react";
import { Loader2, RefreshCw } from "lucide-react";
import { Button } from "@/components/ui/button";
import { DataTable } from "@/components/shared/data-table";
import { PageHeading } from "@/components/shared/page-heading";
import { ErrorState } from "@/components/shared/error-state";
import { StatusBadge } from "@/components/shared/status-badge";
import { farmerApi } from "@/lib/farmer/api";
import { formatDateTime, formatSle } from "@/lib/farmer/format";
import type { FarmerOrder } from "@/lib/farmer/types";

export default function FarmerOrdersPage() {
  const [orders, setOrders] = useState<FarmerOrder[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  const load = useCallback(async () => {
    try {
      setOrders(await farmerApi.orders());
      setError(null);
    } catch (loadError) {
      setError(loadError instanceof Error ? loadError.message : "Unable to load your orders.");
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    const timer = window.setTimeout(() => { void load(); }, 0);
    return () => window.clearTimeout(timer);
  }, [load]);

  if (loading) return <div className="space-y-4"><Loader2 aria-hidden="true" className="size-6 animate-spin" /><p className="text-sm text-muted-foreground">Loading your orders…</p></div>;
  if (error) return <ErrorState title="Unable to load orders" description={error} onRetry={() => { setLoading(true); setError(null); void load(); }} />;

  return <>
    <PageHeading title="My orders" description="Orders from buyers for your produce. Open an order to accept or reject individual items." />
    <DataTable
      rows={orders}
      rowKey={(order) => order.id}
      emptyTitle="No orders yet"
      emptyDescription="Orders placed by buyers for your listings will appear here."
      columns={[
        { key: "reference", header: "Order", render: (order) => <div className="font-medium">{order.order_reference}</div> },
        { key: "buyer", header: "Buyer", render: (order) => order.buyer_username },
        { key: "status", header: "Status", render: (order) => <StatusBadge status={order.status} /> },
        { key: "total", header: "Total", render: (order) => formatSle(order.total_value) },
        { key: "created", header: "Created", render: (order) => <span className="text-muted-foreground text-sm">{formatDateTime(order.created_at)}</span> },
        { key: "action", header: "", render: (order) => <Button asChild variant="outline" size="sm"><Link href={`/dashboard/farmer/orders/${order.id}`}>View</Link></Button> },
      ]}
    />
    <Button variant="outline" size="sm" onClick={() => { setLoading(true); setError(null); void load(); }} disabled={loading} className="mt-6">
      {loading ? <Loader2 aria-hidden="true" className="size-3 animate-spin mr-2" /> : <RefreshCw aria-hidden="true" className="size-3" />}Refresh
    </Button>
  </>;
}
