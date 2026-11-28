"use client";

import { useState } from "react";
import Link from "next/link";
import { ArrowUpRight, MapPin, PackageCheck } from "lucide-react";
import { EmptyState } from "@/components/shared/empty-state";
import { Button } from "@/components/ui/button";
import { Card, CardContent } from "@/components/ui/card";
import type { TransporterDelivery } from "@/lib/transporter/types";

const statusStyles: Record<TransporterDelivery["status"], string> = {
  "Pending Assignment": "bg-amber-50 text-amber-800 ring-amber-200",
  Assigned: "bg-blue-50 text-blue-800 ring-blue-200",
  "Pickup Scheduled": "bg-indigo-50 text-indigo-800 ring-indigo-200",
  Collected: "bg-violet-50 text-violet-800 ring-violet-200",
  "In Transit": "bg-primary-soft text-primary ring-primary/20",
  Delivered: "bg-emerald-50 text-emerald-800 ring-emerald-200",
  Failed: "bg-destructive/10 text-destructive ring-destructive/20",
  Cancelled: "bg-muted text-muted-foreground ring-border",
};

export function DeliveryList({ deliveries, emptyTitle = "No deliveries yet", emptyDescription = "Assigned deliveries will appear here when an administrator assigns them to you." }: {
  deliveries: TransporterDelivery[]; emptyTitle?: string; emptyDescription?: string;
}) {
  const [query, setQuery] = useState("");
  const filtered = deliveries.filter((delivery) => `${delivery.delivery_reference} ${delivery.order_reference} ${delivery.status} ${delivery.pickup_location} ${delivery.destination}`.toLowerCase().includes(query.toLowerCase()));
  return <div className="space-y-4">
    <label className="sr-only" htmlFor="delivery-search">Search deliveries</label>
    <input id="delivery-search" type="search" value={query} onChange={(event) => setQuery(event.target.value)} placeholder="Search by reference, location or status" className="h-10 w-full rounded-lg border border-border bg-white px-3 text-sm outline-none focus-visible:ring-3 focus-visible:ring-ring/40" />
    {filtered.length ? <div className="grid gap-4 xl:grid-cols-2">{filtered.map((delivery) => <Card key={delivery.id} className="bg-white">
      <CardContent className="space-y-4">
        <div className="flex flex-wrap items-start justify-between gap-3">
          <div><p className="text-xs text-muted-foreground">{delivery.delivery_reference}</p><h2 className="mt-1 font-semibold">Order {delivery.order_reference}</h2></div>
          <span className={`rounded-full px-2.5 py-1 text-xs font-semibold ring-1 ${statusStyles[delivery.status]}`}>{delivery.status}</span>
        </div>
        <div className="space-y-2 text-sm text-secondary">
          <p className="flex gap-2"><MapPin aria-hidden="true" className="mt-0.5 size-4 shrink-0 text-primary" /><span><span className="font-medium text-foreground">Pickup</span> · {delivery.pickup_location}</span></p>
          <p className="flex gap-2"><PackageCheck aria-hidden="true" className="mt-0.5 size-4 shrink-0 text-primary" /><span><span className="font-medium text-foreground">Drop-off</span> · {delivery.destination}</span></p>
        </div>
        <div className="flex items-center justify-between border-t border-border pt-3">
          <p className="text-xs text-muted-foreground">Updated {new Date(delivery.updated_at).toLocaleDateString()}</p>
          <Button asChild variant="outline" size="sm"><Link href={`/dashboard/transporter/deliveries/${encodeURIComponent(delivery.id)}`}>View details <ArrowUpRight aria-hidden="true" className="size-4" /></Link></Button>
        </div>
      </CardContent>
    </Card>)}</div> : <EmptyState title={query ? "No matching deliveries" : emptyTitle} description={query ? "Try another reference, location or status." : emptyDescription} />}
  </div>;
}
