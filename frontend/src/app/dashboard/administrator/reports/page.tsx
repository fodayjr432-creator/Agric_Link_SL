"use client";
import { useCallback, useEffect, useState } from "react";
import {
  CheckCircle, ClipboardList, Clock, CreditCard, Loader2, Package,
  RefreshCw, ShoppingBasket, Truck, Users, Wallet,
} from "lucide-react";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Skeleton } from "@/components/ui/skeleton";
import { ErrorState } from "@/components/shared/error-state";
import { PageHeading } from "@/components/shared/page-heading";
import { AdminSummaryCard } from "@/features/admin/components/admin-summary-card";
import { adminApi } from "@/lib/admin/api";
import { formatPercent, formatSle } from "@/lib/admin/format";
import type { AdminReport } from "@/lib/admin/types";

export default function AdministratorReportsPage() {
  const [report, setReport] = useState<AdminReport | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  const load = useCallback(async () => {
    try {
      setReport(await adminApi.reports());
      setError(null);
    } catch (loadError) {
      setError(loadError instanceof Error ? loadError.message : "Unable to load reports.");
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    const timer = window.setTimeout(() => { void load(); }, 0);
    return () => window.clearTimeout(timer);
  }, [load]);

  return <>
    <PageHeading
      title="Reports and analytics"
      description="Only metrics actually returned by the Django reporting endpoint are shown."
      action={<Button variant="outline" onClick={() => { setLoading(true); setError(null); void load(); }} disabled={loading}>
        {loading ? <Loader2 aria-hidden="true" className="size-4 animate-spin" /> : <RefreshCw aria-hidden="true" className="size-4" />}Refresh
      </Button>}
    />
    {loading ? <Skeleton className="h-72 rounded-xl" /> : error ? <ErrorState title="Unable to load reports" description={error} onRetry={() => { setLoading(true); setError(null); void load(); }} /> : report ? <>
      <div className="grid gap-4 sm:grid-cols-2 xl:grid-cols-3">
        <AdminSummaryCard label="Registered farmers" value={report.total_registered_farmers} icon={Users} />
        <AdminSummaryCard label="Registered buyers" value={report.total_registered_buyers} icon={ShoppingBasket} />
        <AdminSummaryCard label="Transporters" value={report.total_transporters} icon={Truck} />
        <AdminSummaryCard label="Active listings" value={report.total_active_listings} icon={Package} />
        <AdminSummaryCard label="Total orders" value={report.total_orders} icon={ClipboardList} />
        <AdminSummaryCard label="Completed orders" value={report.completed_orders} icon={CheckCircle} />
        <AdminSummaryCard label="Pending orders" value={report.pending_orders} icon={Clock} />
        <AdminSummaryCard label="Recorded sales" value={formatSle(report.total_recorded_sales)} description="Sum of completed order totals." icon={Wallet} />
        <AdminSummaryCard label="Successful simulated payments" value={report.total_successful_simulated_payments} description="Count only. No real funds are represented." icon={CreditCard} />
      </div>
      <Card className="mt-6">
        <CardHeader><CardTitle>Order-based delivery performance</CardTitle></CardHeader>
        <CardContent>
          <p className="mb-4 text-sm text-muted-foreground">The backend calculates this section from orders, not delivery records.</p>
          <div className="grid gap-3 sm:grid-cols-4">
            <div><p className="text-sm text-muted-foreground">Orders</p><p className="font-semibold">{report.delivery_performance.total_orders}</p></div>
            <div><p className="text-sm text-muted-foreground">Delivered orders</p><p className="font-semibold">{report.delivery_performance.delivered}</p></div>
            <div><p className="text-sm text-muted-foreground">Completed orders</p><p className="font-semibold">{report.delivery_performance.completed}</p></div>
            <div><p className="text-sm text-muted-foreground">Completion rate</p><p className="font-semibold">{formatPercent(report.delivery_performance.completion_rate)}</p></div>
          </div>
        </CardContent>
      </Card>
      <p className="mt-6 rounded-xl border border-primary/15 bg-secondary p-4 text-sm leading-6 text-secondary-foreground">Totals for all registered users, escrow balances, delivery counts, cancellations and market-price analytics are not available from this endpoint and are not shown.</p>
    </> : null}
  </>;
}