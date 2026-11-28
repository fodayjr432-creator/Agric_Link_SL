"use client";
import { useCallback, useEffect, useState } from "react";
import {
  CheckCircle, ClipboardList, Clock, CreditCard, Loader2, Package,
  RefreshCw, ShoppingBasket, Truck, Users, Wallet,
} from "lucide-react";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Skeleton } from "@/components/ui/skeleton";
import { EmptyState } from "@/components/shared/empty-state";
import { ErrorState } from "@/components/shared/error-state";
import { PageHeading } from "@/components/shared/page-heading";
import { ActivityList } from "./activity-list";
import { AdminSummaryCard } from "./admin-summary-card";
import { adminApi } from "@/lib/admin/api";
import { formatSle } from "@/lib/admin/format";
import type { ActivityLog, AdminReport } from "@/lib/admin/types";

export function AdministratorOverview() {
  const [report, setReport] = useState<AdminReport | null>(null);
  const [activity, setActivity] = useState<ActivityLog[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  const load = useCallback(async () => {
    try {
      const [nextReport, nextActivity] = await Promise.all([adminApi.reports(), adminApi.activityLogs()]);
      setReport(nextReport);
      setActivity(nextActivity);
      setError(null);
    } catch (loadError) {
      setError(loadError instanceof Error ? loadError.message : "Unable to load the administrator overview.");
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
      title="Administrator overview"
      description="Live operational totals from the verified Django reporting and activity endpoints."
      action={<Button variant="outline" onClick={() => { setLoading(true); setError(null); void load(); }} disabled={loading}>
        {loading ? <Loader2 aria-hidden="true" className="size-4 animate-spin" /> : <RefreshCw aria-hidden="true" className="size-4" />}
        Refresh
      </Button>}
    />
    {loading ? <div className="grid gap-4 sm:grid-cols-2 xl:grid-cols-3">
      {Array.from({ length: 6 }).map((_, index) => <Skeleton className="h-28 rounded-xl" key={index} />)}
    </div> : error ? <ErrorState title="Unable to load overview" description={error} onRetry={() => { setLoading(true); setError(null); void load(); }} /> : report ? <>
      <div className="grid gap-4 sm:grid-cols-2 xl:grid-cols-3">
        <AdminSummaryCard label="Registered farmers" value={report.total_registered_farmers} icon={Users} />
        <AdminSummaryCard label="Registered buyers" value={report.total_registered_buyers} icon={ShoppingBasket} />
        <AdminSummaryCard label="Transporters" value={report.total_transporters} icon={Truck} />
        <AdminSummaryCard label="Active listings" value={report.total_active_listings} description="Active listings with stock greater than zero." icon={Package} />
        <AdminSummaryCard label="Total orders" value={report.total_orders} icon={ClipboardList} />
        <AdminSummaryCard label="Completed orders" value={report.completed_orders} icon={CheckCircle} />
        <AdminSummaryCard label="Pending orders" value={report.pending_orders} icon={Clock} />
        <AdminSummaryCard label="Recorded sales" value={formatSle(report.total_recorded_sales)} description="Sum of completed order totals." icon={Wallet} />
        <AdminSummaryCard label="Successful simulated payments" value={report.total_successful_simulated_payments} description="Count only. Payments are simulated, not real funds." icon={CreditCard} />
      </div>
      <Card className="mt-6">
        <CardHeader><CardTitle>Recent activity</CardTitle></CardHeader>
        <CardContent>
          {activity.length ? <ActivityList logs={activity.slice(0, 8)} /> : <EmptyState title="No activity yet" description="Activity records will appear as users and administrators interact with the platform." />}
        </CardContent>
      </Card>
      <p className="mt-6 rounded-xl border border-primary/15 bg-secondary p-4 text-sm leading-6 text-secondary-foreground">No total registered users, escrow balances or unsupported operational metrics are shown because the backend does not expose them.</p>
    </> : null}
  </>;
}