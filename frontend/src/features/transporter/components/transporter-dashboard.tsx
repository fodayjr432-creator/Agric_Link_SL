"use client";

import { useCallback, useEffect, useState } from "react";
import Link from "next/link";
import { Clock3, History, Loader2, RefreshCw, Truck } from "lucide-react";
import { ErrorState } from "@/components/shared/error-state";
import { PageHeading } from "@/components/shared/page-heading";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Skeleton } from "@/components/ui/skeleton";
import type { TransporterProfile } from "@/types/auth";
import { transporterApi } from "@/lib/transporter/api";
import type { TransporterDelivery } from "@/lib/transporter/types";
import { DeliveryList } from "./delivery-list";

export function TransporterDashboard({ profile }: { profile: TransporterProfile }) {
  const [deliveries, setDeliveries] = useState<TransporterDelivery[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const load = useCallback(async () => {
    try { setDeliveries(await transporterApi.deliveries(profile.user_id)); setError(null); }
    catch (cause) { setError(cause instanceof Error ? cause.message : "Unable to load assigned deliveries."); }
    finally { setLoading(false); }
  }, [profile.user_id]);
  useEffect(() => { const timer = window.setTimeout(() => { void load(); }, 0); return () => window.clearTimeout(timer); }, [load]);

  if (loading) return <div className="space-y-6"><Skeleton className="h-16 w-full"/><div className="grid gap-4 sm:grid-cols-3">{[0,1,2].map((item) => <Skeleton key={item} className="h-28" />)}</div><Skeleton className="h-64"/></div>;
  if (error) return <ErrorState title="Unable to load transporter dashboard" description={error} onRetry={() => { setLoading(true); void load(); }} />;
  const active = deliveries.filter((item) => ["Assigned", "Pickup Scheduled", "Collected", "In Transit"].includes(item.status));
  const completed = deliveries.filter((item) => item.status === "Delivered");
  const recent = [...deliveries].sort((a,b) => b.updated_at.localeCompare(a.updated_at)).slice(0, 5);
  return <>
    <PageHeading title="Transporter dashboard" description="Review your assigned work and update delivery progress." action={<Button variant="outline" onClick={() => { setLoading(true); void load(); }} disabled={loading}>{loading ? <Loader2 className="size-4 animate-spin"/> : <RefreshCw className="size-4"/>} Refresh</Button>} />
    <div className="mb-6 grid gap-4 sm:grid-cols-3">
      <Summary title="Assigned deliveries" value={deliveries.length} icon={Truck}/>
      <Summary title="Active deliveries" value={active.length} icon={Clock3}/>
      <Summary title="Delivered" value={completed.length} icon={History}/>
    </div>
    <div className="grid gap-6 xl:grid-cols-[minmax(0,1.6fr)_minmax(280px,0.8fr)]">
      <section><div className="mb-4 flex items-center justify-between"><h2 className="text-lg font-semibold">Active deliveries</h2><Button asChild variant="link"><Link href="/dashboard/transporter/deliveries">All deliveries</Link></Button></div><DeliveryList deliveries={active} /></section>
      <Card className="h-fit bg-white"><CardHeader><CardTitle>Recent activity</CardTitle></CardHeader><CardContent>{recent.length ? <ul className="space-y-4">{recent.map((item) => <li key={item.id} className="border-b border-border pb-3 last:border-0"><p className="text-sm font-medium">{item.delivery_reference}</p><p className="mt-1 text-xs text-muted-foreground">{item.status} · {new Date(item.updated_at).toLocaleString()}</p></li>)}</ul> : <p className="text-sm text-muted-foreground">Your assigned delivery activity will appear here.</p>}</CardContent></Card>
    </div>
    <p className="mt-6 rounded-xl border border-primary/15 bg-secondary p-4 text-sm leading-6 text-secondary-foreground">Unassigned deliveries are not shown here: the current endpoint shares pickup and destination details with every transporter and does not provide an accept action. Ask an administrator to assign a delivery to your account.</p>
  </>;
}

function Summary({ title, value, icon: Icon }: { title: string; value: number; icon: typeof Truck }) {
  return <Card className="bg-white"><CardContent className="flex items-center justify-between"><div><p className="text-sm text-muted-foreground">{title}</p><p className="mt-2 text-2xl font-semibold">{value}</p></div><span className="rounded-xl bg-primary-soft p-3 text-primary"><Icon aria-hidden="true" className="size-5"/></span></CardContent></Card>;
}
