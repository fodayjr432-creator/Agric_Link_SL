"use client";

import { useCallback, useEffect, useState } from "react";
import { useRouter } from "next/navigation";
import { ArrowLeft, Loader2, PackageCheck, RefreshCw } from "lucide-react";
import Link from "next/link";
import { Alert, AlertDescription, AlertTitle } from "@/components/ui/alert";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { ErrorState } from "@/components/shared/error-state";
import { PageHeading } from "@/components/shared/page-heading";
import { StatusBadge } from "@/components/shared/status-badge";
import { Skeleton } from "@/components/ui/skeleton";
import { transporterApi } from "@/lib/transporter/api";
import type { DeliveryAction, TransporterDelivery } from "@/lib/transporter/types";

const nextActions: Partial<Record<TransporterDelivery["status"], { action: DeliveryAction; label: string; confirm: string }[]>> = {
  Assigned: [{ action: "pickup", label: "Schedule pickup", confirm: "Schedule pickup for this delivery?" }, { action: "failed", label: "Mark failed", confirm: "Mark this delivery as failed?" }, { action: "cancel", label: "Cancel delivery", confirm: "Cancel this delivery?" }],
  "Pickup Scheduled": [{ action: "collected", label: "Mark collected", confirm: "Confirm that the goods have been collected?" }, { action: "failed", label: "Mark failed", confirm: "Mark this delivery as failed?" }, { action: "cancel", label: "Cancel delivery", confirm: "Cancel this delivery?" }],
  Collected: [{ action: "in-transit", label: "Start transit", confirm: "Mark this delivery as in transit?" }, { action: "failed", label: "Mark failed", confirm: "Mark this delivery as failed?" }],
  "In Transit": [{ action: "delivered", label: "Mark delivered", confirm: "Confirm the goods have reached the destination?" }, { action: "failed", label: "Mark failed", confirm: "Mark this delivery as failed?" }],
};

export function DeliveryWorkspace({ deliveryId, transporterId, mode = "active" }: { deliveryId?: string; transporterId: string; mode?: "active" | "history" }) {
  const router = useRouter();
  const [deliveries, setDeliveries] = useState<TransporterDelivery[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [actionError, setActionError] = useState<string | null>(null);
  const [success, setSuccess] = useState<string | null>(null);
  const [acting, setActing] = useState(false);
  const load = useCallback(async () => {
    try {
      if (deliveryId) setDeliveries([await transporterApi.delivery(deliveryId)]);
      else setDeliveries(await transporterApi.deliveries(transporterId));
      setError(null);
    } catch (cause) { setError(cause instanceof Error ? cause.message : "Unable to load deliveries."); }
    finally { setLoading(false); }
  }, [deliveryId, transporterId]);
  useEffect(() => { const timer = window.setTimeout(() => { void load(); }, 0); return () => window.clearTimeout(timer); }, [load]);

  async function update(delivery: TransporterDelivery, action: DeliveryAction, label: string, confirmation: string) {
    if (!window.confirm(confirmation)) return;
    setActing(true); setActionError(null); setSuccess(null);
    try {
      const updated = await transporterApi.updateDelivery(delivery.id, action);
      setDeliveries((current) => current.map((item) => item.id === delivery.id ? updated : item));
      setSuccess(`${delivery.delivery_reference} updated to ${updated.status}.`);
      router.refresh();
    } catch (cause) { setActionError(cause instanceof Error ? cause.message : `Unable to ${label.toLowerCase()}.`); }
    finally { setActing(false); }
  }

  if (loading) return <div className="space-y-4"><Skeleton className="h-14"/><Skeleton className="h-64"/></div>;
  if (error) return <ErrorState title="Unable to load deliveries" description={error} onRetry={() => { setLoading(true); void load(); }} />;
  const items = deliveryId ? deliveries : deliveries.filter((item) => mode === "history"
    ? ["Delivered", "Failed", "Cancelled"].includes(item.status)
    : !["Delivered", "Failed", "Cancelled"].includes(item.status));
  return <>
    {deliveryId && <Button asChild variant="ghost" className="mb-3"><Link href="/dashboard/transporter/deliveries"><ArrowLeft aria-hidden="true" className="size-4"/> Back to deliveries</Link></Button>}
    <PageHeading title={deliveryId ? "Delivery details" : mode === "history" ? "Delivery history" : "Assigned deliveries"} description={deliveryId ? "Review the assignment and update its status as work progresses." : "Only deliveries assigned to your transporter account are listed."} action={!deliveryId ? <Button variant="outline" onClick={() => { setLoading(true); void load(); }}><RefreshCw aria-hidden="true" className="size-4"/> Refresh</Button> : undefined}/>
    {actionError && <Alert variant="destructive" className="mb-4"><AlertTitle>Delivery was not updated</AlertTitle><AlertDescription>{actionError}</AlertDescription></Alert>}
    {success && <Alert className="mb-4"><AlertTitle>Update saved</AlertTitle><AlertDescription>{success}</AlertDescription></Alert>}
    {items.length ? <div className="space-y-4">{items.map((delivery) => <Card key={delivery.id} className="bg-white">
      <CardHeader className="flex-row items-start justify-between gap-4"><div><p className="text-xs text-muted-foreground">{delivery.delivery_reference}</p><CardTitle className="mt-1">Order {delivery.order_reference}</CardTitle></div><StatusBadge status={delivery.status}/></CardHeader>
      <CardContent className="space-y-5">
        <dl className="grid gap-4 sm:grid-cols-2"><Info label="Pickup location" value={delivery.pickup_location}/><Info label="Destination" value={delivery.destination}/><Info label="Estimated delivery cost" value={`SLE ${Number(delivery.estimated_cost).toLocaleString(undefined, { minimumFractionDigits: 2, maximumFractionDigits: 2 })}`}/><Info label="Last updated" value={new Date(delivery.updated_at).toLocaleString()}/>{delivery.buyer_confirmed_at && <Info label="Buyer receipt" value={`Confirmed ${new Date(delivery.buyer_confirmed_at).toLocaleString()}`}/>}</dl>
        <p className="text-xs leading-5 text-muted-foreground">The cost shown is the delivery estimate recorded on the request. It is not transporter earnings.</p>
        {nextActions[delivery.status]?.length ? <div className="flex flex-wrap gap-2 border-t border-border pt-4">{nextActions[delivery.status]?.map((item, index) => <Button key={item.action} variant={item.action === "failed" || item.action === "cancel" ? "outline" : index === 0 ? "default" : "outline"} disabled={acting} onClick={() => void update(delivery, item.action, item.label, item.confirm)}>{acting && index === 0 ? <Loader2 aria-hidden="true" className="size-4 animate-spin"/> : null}{item.label}</Button>)}</div> : <p className="flex items-center gap-2 border-t border-border pt-4 text-sm text-muted-foreground"><PackageCheck aria-hidden="true" className="size-4"/>No further transporter action is available for this status.</p>}
      </CardContent>
    </Card>)}</div> : <div className="rounded-xl border border-dashed bg-white p-10 text-center"><TruckIcon/><h2 className="mt-3 font-semibold">{deliveryId ? "Delivery unavailable" : "No active deliveries"}</h2><p className="mx-auto mt-2 max-w-md text-sm leading-6 text-muted-foreground">{deliveryId ? "This delivery may not exist or may not be assigned to your account." : "Assigned deliveries that are not yet complete will appear here."}</p>{deliveryId && <Button asChild variant="outline" className="mt-4"><Link href="/dashboard/transporter/deliveries">View assigned deliveries</Link></Button>}</div>}
  </>;
}

function Info({ label, value }: { label: string; value: string }) { return <div><dt className="text-xs font-medium uppercase tracking-wide text-muted-foreground">{label}</dt><dd className="mt-1 break-words text-sm font-medium">{value}</dd></div>; }
function TruckIcon() { return <span className="mx-auto flex size-12 items-center justify-center rounded-full bg-primary-soft text-primary"><PackageCheck aria-hidden="true" className="size-6"/></span>; }
