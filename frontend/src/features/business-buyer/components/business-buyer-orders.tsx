"use client";

import Link from "next/link";
import { useCallback, useEffect, useMemo, useState } from "react";
import { Loader2, RefreshCw, ShoppingBasket } from "lucide-react";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { DataTable } from "@/components/shared/data-table";
import { EmptyState } from "@/components/shared/empty-state";
import { ErrorState } from "@/components/shared/error-state";
import { PageHeading } from "@/components/shared/page-heading";
import { StatusBadge } from "@/components/shared/status-badge";
import { buyerApi } from "@/lib/buyer/api";
import type { BuyerOrder } from "@/lib/buyer/types";
import { formatDateTime, formatSle } from "@/lib/farmer/format";

const basePath = "/dashboard/business-buyer";
export function BusinessBuyerOrders() {
  const [orders, setOrders] = useState<BuyerOrder[]>([]);
  const [query, setQuery] = useState("");
  const [status, setStatus] = useState("all");
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const load = useCallback(async () => { try { setOrders(await buyerApi.orders()); setError(null); } catch (cause) { setError(cause instanceof Error ? cause.message : "Unable to load business orders."); } finally { setLoading(false); } }, []);
  useEffect(() => { const timer = window.setTimeout(() => void load(), 0); return () => window.clearTimeout(timer); }, [load]);
  const filtered = useMemo(() => orders.filter((order) => order.order_reference.toLowerCase().includes(query.trim().toLowerCase()) && (status === "all" || order.status === status)), [orders, query, status]);
  if (loading) return <p role="status" className="flex items-center gap-2 text-sm text-muted-foreground"><Loader2 className="size-4 animate-spin"/>Loading business orders…</p>;
  if (error) return <ErrorState title="Business orders unavailable" description={error} onRetry={() => { setLoading(true); void load(); }}/>;
  const statuses = [...new Set(orders.map((order) => order.status))].sort();
  return <>
    <PageHeading title="Business orders" description="Search and review orders placed by your business buyer account." action={<Button asChild><Link href="/marketplace"><ShoppingBasket aria-hidden="true"/>Browse marketplace</Link></Button>}/>
    <div className="mb-4 grid gap-3 sm:grid-cols-[minmax(0,1fr)_220px]"><Input aria-label="Search by order reference" value={query} onChange={(event) => setQuery(event.target.value)} placeholder="Search order reference"/><select aria-label="Filter by order status" value={status} onChange={(event) => setStatus(event.target.value)} className="h-10 rounded-lg border bg-white px-3 text-sm"><option value="all">All statuses</option>{statuses.map((item) => <option key={item} value={item}>{item}</option>)}</select></div>
    {filtered.length ? <DataTable rows={filtered} rowKey={(order) => order.id} columns={[
      { key: "reference", header: "Order", render: (order) => <Link className="font-medium text-primary hover:underline" href={`${basePath}/orders/${order.id}`}>{order.order_reference}</Link> },
      { key: "items", header: "Items", render: (order) => order.items.length },
      { key: "status", header: "Status", render: (order) => <StatusBadge status={order.status === "Paid" ? "Payment state recorded" : order.status}/> },
      { key: "total", header: "Total", render: (order) => formatSle(order.total_value) },
      { key: "date", header: "Placed", render: (order) => <span className="text-sm text-muted-foreground">{formatDateTime(order.created_at)}</span> },
      { key: "action", header: "", render: (order) => <Button asChild size="sm" variant="outline"><Link href={`${basePath}/orders/${order.id}`}>View order</Link></Button> },
    ]}/> : <EmptyState title={orders.length ? "No matching orders" : "No business orders yet"} description={orders.length ? "Try another reference or status." : "Orders you place through the marketplace will appear here."} action={!orders.length ? <Button asChild className="mt-4"><Link href="/marketplace">Browse produce</Link></Button> : undefined}/>}
    <Button variant="outline" size="sm" className="mt-5" disabled={loading} onClick={() => { setLoading(true); void load(); }}>{loading ? <Loader2 className="size-4 animate-spin"/> : <RefreshCw className="size-4"/>}Refresh</Button>
  </>;
}
