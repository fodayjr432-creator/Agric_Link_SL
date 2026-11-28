"use client";
import { useCallback, useEffect, useMemo, useState } from "react";
import { Loader2, RefreshCw } from "lucide-react";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { Skeleton } from "@/components/ui/skeleton";
import { ErrorState } from "@/components/shared/error-state";
import { PageHeading } from "@/components/shared/page-heading";
import { OrderTable } from "@/features/admin/components/order-table";
import { adminApi } from "@/lib/admin/api";
import type { AdminOrder } from "@/lib/admin/types";

export default function AdministratorOrdersPage() {
  const [orders, setOrders] = useState<AdminOrder[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [status, setStatus] = useState("all");
  const [search, setSearch] = useState("");

  const load = useCallback(async () => {
    try {
      setOrders(await adminApi.orders());
      setError(null);
    } catch (loadError) {
      setError(loadError instanceof Error ? loadError.message : "Unable to load orders.");
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    const timer = window.setTimeout(() => { void load(); }, 0);
    return () => window.clearTimeout(timer);
  }, [load]);

  const statuses = useMemo(() => Array.from(new Set(orders.map((order) => order.status))).sort(), [orders]);
  const filtered = useMemo(() => orders.filter((order) => {
    const matchesStatus = status === "all" || order.status === status;
    const query = search.trim().toLowerCase();
    const matchesSearch = !query || order.order_reference.toLowerCase().includes(query) || order.buyer_username.toLowerCase().includes(query);
    return matchesStatus && matchesSearch;
  }), [orders, status, search]);

  return <>
    <PageHeading
      title="Order monitoring"
      description="Read-only view of all orders. No administrator order-status modification is available."
      action={<Button variant="outline" onClick={() => { setLoading(true); setError(null); void load(); }} disabled={loading}>
        {loading ? <Loader2 aria-hidden="true" className="size-4 animate-spin" /> : <RefreshCw aria-hidden="true" className="size-4" />}Refresh
      </Button>}
    />
    <div className="mb-4 flex flex-col gap-3 sm:flex-row">
      <Input aria-label="Search orders" placeholder="Search order reference or buyer" value={search} onChange={(event) => setSearch(event.target.value)} className="sm:max-w-sm" />
      <select aria-label="Filter by order status" value={status} onChange={(event) => setStatus(event.target.value)} className="h-8 rounded-lg border border-input bg-transparent px-2.5 py-1 text-sm outline-none focus-visible:border-ring focus-visible:ring-3 focus-visible:ring-ring/50">
        <option value="all">All statuses</option>
        {statuses.map((item) => <option key={item} value={item}>{item}</option>)}
      </select>
    </div>
    {loading ? <Skeleton className="h-64 rounded-xl" /> : error ? <ErrorState title="Unable to load orders" description={error} onRetry={() => { setLoading(true); setError(null); void load(); }} /> : <OrderTable orders={filtered} />}
  </>;
}