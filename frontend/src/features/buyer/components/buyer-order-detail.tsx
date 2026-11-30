"use client";
import Link from "next/link";
import { useCallback, useEffect, useState } from "react";
import { useParams } from "next/navigation";
import { ArrowLeft, Loader2, RefreshCw } from "lucide-react";
import { Alert, AlertDescription, AlertTitle } from "@/components/ui/alert";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Field } from "@/components/shared/field";
import { PageHeading } from "@/components/shared/page-heading";
import { StatusBadge } from "@/components/shared/status-badge";
import { Input } from "@/components/ui/input";
import { buyerApi } from "@/lib/buyer/api";
import type { BuyerDelivery, BuyerOrder, BuyerPayment } from "@/lib/buyer/types";
import { formatDateTime, formatSle } from "@/lib/farmer/format";

export function BuyerOrderDetail({ basePath = "/dashboard/buyer" }: { basePath?: string }) {
  const { orderId } = useParams<{ orderId: string }>();
  const [order, setOrder] = useState<BuyerOrder | null>(null);
  const [payments, setPayments] = useState<BuyerPayment[]>([]);
  const [deliveries, setDeliveries] = useState<BuyerDelivery[]>([]);
  const [loading, setLoading] = useState(true);
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [notice, setNotice] = useState<string | null>(null);
  const [pickup, setPickup] = useState("");
  const [destination, setDestination] = useState("");
  const [deliveryCost, setDeliveryCost] = useState("");
  const load = useCallback(async () => {
    try {
      const [nextOrder, nextPayments, nextDeliveries] = await Promise.all([buyerApi.order(orderId), buyerApi.payments(orderId), buyerApi.deliveries(orderId)]);
      setOrder(nextOrder); setPayments(nextPayments); setDeliveries(nextDeliveries); setError(null);
    } catch (cause) { setError(cause instanceof Error ? cause.message : "Unable to load order details."); }
    finally { setLoading(false); }
  }, [orderId]);
  useEffect(() => { const timer = window.setTimeout(() => void load(), 0); return () => window.clearTimeout(timer); }, [load]);
  async function perform(action: () => Promise<unknown>, success: string) {
    setBusy(true); setError(null); setNotice(null);
    try { await action(); setNotice(success); await load(); }
    catch (cause) {
      const message = cause instanceof Error ? cause.message : "The requested action could not be completed.";
      await load();
      setError(message);
    }
    finally { setBusy(false); }
  }
  async function startSimulation() {
    if (!order || busy) return;
    await perform(() => buyerApi.initiatePayment(order.id, order.total_value), "Simulation payment record created. Choose a simulated provider response below. No real payment was made.");
  }
  async function simulateResult(payment: BuyerPayment, success: boolean) {
    if (busy) return;
    await perform(() => buyerApi.simulatePayment(payment.id, success), success
      ? "The backend simulated a successful provider response. No real payment was made."
      : "The backend simulated a failed provider response. No real payment was made.");
  }
  async function requestDelivery(event: React.FormEvent<HTMLFormElement>) {
    event.preventDefault();
    if (!order || busy) return;
    const cost = Number(deliveryCost);
    if (!pickup.trim() || !destination.trim() || !Number.isFinite(cost) || cost <= 0) { setError("Enter pickup, destination and a delivery charge greater than zero."); return; }
    await perform(() => buyerApi.requestDelivery({ order_id: order.id, pickup_location: pickup.trim(), destination: destination.trim(), estimated_cost: String(cost) }), "Delivery request submitted. It is now awaiting transporter assignment.");
  }
  if (loading) return <p className="flex items-center gap-2 text-sm text-muted-foreground"><Loader2 className="size-4 animate-spin" />Loading order…</p>;
  if (error && !order) return <Alert variant="destructive"><AlertTitle>Order unavailable</AlertTitle><AlertDescription>{error}<Button className="mt-3" size="sm" variant="outline" onClick={() => { setLoading(true); void load(); }}>Try again</Button></AlertDescription></Alert>;
  if (!order) return null;
  const pendingPayment = payments.find((payment) => payment.status === "Pending");
  // Delivery is requestable whenever the backend has recorded a paid order with a
  // successful or held payment. The backend accepts this regardless of whether the
  // payment method was a simulation, so the frontend must not be stricter than the API.
  const hasPaidPayment = payments.some((payment) => ["Successful", "Held"].includes(payment.status));
  const canRequestDelivery = order.status === "Paid" && hasPaidPayment;
  const canCancel = ["Pending", "Accepted", "Payment Pending"].includes(order.status) && !busy;
  const subtotal = order.subtotal;
  // The buyer pays the produce total plus the buyer-paid delivery charge. Both are
  // real backend values (order.total_value and delivery.estimated_cost); their sum is
  // the actual amount due from the buyer. Commission is farmer-paid and never added here.
  const deliveryCharge = deliveries.length ? Number(deliveries[0].estimated_cost) : null;
  const hasDeliveryCharge = deliveryCharge !== null && Number.isFinite(deliveryCharge);
  const totalBuyerPayment = hasDeliveryCharge ? Number(order.total_value) + (deliveryCharge as number) : null;
  return <>
    <PageHeading title={`Order ${order.order_reference}`} description="Order status, payment record and available delivery information." action={<Button asChild variant="outline"><Link href={`${basePath}/orders`}><ArrowLeft aria-hidden="true" />Back to orders</Link></Button>} />
    {error && <Alert variant="destructive" className="mb-4"><AlertTitle>Action unavailable</AlertTitle><AlertDescription>{error}</AlertDescription></Alert>}
    {notice && <Alert className="mb-4"><AlertTitle>Update</AlertTitle><AlertDescription>{notice}</AlertDescription></Alert>}
    <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-4"><Card><CardHeader><CardTitle>Status</CardTitle></CardHeader><CardContent><StatusBadge status={order.status} /></CardContent></Card><Card><CardHeader><CardTitle>Order total</CardTitle></CardHeader><CardContent><p className="font-semibold">{formatSle(order.total_value)}</p></CardContent></Card><Card><CardHeader><CardTitle>Items</CardTitle></CardHeader><CardContent><p className="font-semibold">{order.items.length}</p></CardContent></Card><Card><CardHeader><CardTitle>Placed</CardTitle></CardHeader><CardContent><p className="text-sm">{formatDateTime(order.created_at)}</p></CardContent></Card></div>
    <Card className="mt-6"><CardHeader><CardTitle>Order items</CardTitle></CardHeader><CardContent className="divide-y">{order.items.map((item) => <div key={item.id} className="flex flex-wrap items-center justify-between gap-3 py-3 first:pt-0 last:pb-0"><div><p className="font-medium">{item.listing_name}</p><p className="text-xs text-muted-foreground">{item.quantity} × {formatSle(item.unit_price)}</p></div><p className="font-semibold">{formatSle(item.subtotal)}</p></div>)}</CardContent></Card>
    <Card className="mt-6"><CardHeader><CardTitle>Transaction summary</CardTitle><p className="text-sm text-muted-foreground">Figures below come directly from the order record. No commission or farmer proceeds are shown because the backend does not calculate or return them yet.</p></CardHeader><CardContent className="space-y-2 text-sm">
      <div className="flex justify-between"><span className="text-muted-foreground">Produce subtotal</span><span className="font-medium">{formatSle(subtotal)}</span></div>
      <div className="flex justify-between"><span className="text-muted-foreground">Buyer delivery charge</span><span className="font-medium">{deliveries.length ? formatSle(deliveries[0].estimated_cost) : "Not yet requested"}</span></div>
      <div className="flex justify-between border-t pt-2"><span className="text-muted-foreground">Order total (produce)</span><span className="font-semibold">{formatSle(order.total_value)}</span></div>
      {totalBuyerPayment !== null && <div className="flex justify-between border-t pt-2"><span className="text-muted-foreground">Total buyer payment (produce + delivery)</span><span className="font-semibold">{formatSle(totalBuyerPayment)}</span></div>}
      <p className="rounded-lg bg-secondary p-3 text-xs leading-5 text-secondary-foreground">The 5% commission is paid by the farmer, not the buyer, and is not included in the buyer total. Delivery charges are paid by the buyer and are separate from commission. Commission and farmer proceeds are not displayed because the backend does not yet return them.</p>
    </CardContent></Card>
    <div className="mt-6 grid gap-6 lg:grid-cols-2">
      <Card><CardHeader><CardTitle>Payments</CardTitle><p className="text-sm text-muted-foreground">Payment integration is not connected. Actions below use the backend simulator only.</p></CardHeader><CardContent className="space-y-4">
        {payments.map((payment) => <div key={payment.id} className="rounded-lg border p-3"><div className="flex flex-wrap justify-between gap-2"><div><p className="font-medium">{payment.payment_reference}</p><p className="text-xs text-muted-foreground">{payment.method} · {formatDateTime(payment.created_at)}</p></div><div className="flex items-center gap-2"><StatusBadge status={payment.status} />{payment.method === "Simulation only" && <span className="rounded-full border border-border bg-muted px-2 py-0.5 text-xs font-medium text-muted-foreground">Simulated</span>}</div></div><p className="mt-2 text-sm">{formatSle(payment.amount)}{payment.method === "Simulation only" ? " · simulation record, no funds moved" : ""}</p>{payment.status === "Pending" && order.status === "Payment Pending" && <div className="mt-3 flex flex-wrap gap-2"><Button size="sm" disabled={busy} onClick={() => void simulateResult(payment, true)}>{busy && <Loader2 className="size-4 animate-spin" />}Simulate success</Button><Button size="sm" variant="outline" disabled={busy} onClick={() => void simulateResult(payment, false)}>Simulate failure</Button></div>}{payment.status === "Pending" && order.status !== "Payment Pending" && <p className="mt-2 text-xs text-muted-foreground">This pending record can no longer be processed because the order is {order.status.toLowerCase()}.</p>}{payment.confirmed_at && <p className="mt-2 text-xs text-secondary">Provider response recorded {formatDateTime(payment.confirmed_at)}</p>}</div>)}
        {order.status === "Accepted" && !payments.length && <Button disabled={busy} onClick={() => void startSimulation()}>{busy && <Loader2 className="size-4 animate-spin" />}Create payment simulation</Button>}
        {pendingPayment && <p className="text-xs text-secondary">Choose a simulated provider response above. Neither option contacts a real payment provider.</p>}
        {!payments.length && order.status !== "Accepted" && <p className="text-sm text-muted-foreground">No payment record exists for this order.</p>}
        <p className="rounded-lg bg-amber-50 p-3 text-xs leading-5 text-amber-950">A simulated successful result is not a receipt and does not mean real money was paid. In this phase the backend still allows a delivery request after a simulated success; no real funds are involved and no real provider is contacted.</p>
      </CardContent></Card>
      <Card><CardHeader><CardTitle>Delivery</CardTitle><p className="text-sm text-muted-foreground">Delivery charges are paid by the buyer. Delivery availability depends on operational coverage.</p></CardHeader><CardContent className="space-y-4">
        {deliveries.map((delivery) => <div key={delivery.id} className="rounded-lg border p-3"><div className="flex items-center justify-between gap-2"><p className="font-medium">{delivery.delivery_reference}</p><StatusBadge status={delivery.status} /></div><p className="mt-2 text-sm">{delivery.pickup_location} → {delivery.destination}</p><p className="text-sm">Buyer delivery charge: {formatSle(delivery.estimated_cost)}</p>{delivery.transporter_id ? <p className="text-xs text-secondary">Transporter assigned</p> : <p className="text-xs text-muted-foreground">Awaiting transporter assignment</p>}{delivery.status === "Delivered" && !delivery.buyer_confirmed_at && <div className="mt-3"><p className="mb-2 text-xs leading-5 text-secondary">AgriLink allows 24 hours after delivery to inspect and confirm receipt. This page records confirmation; it does not automatically expire the window.</p><Button size="sm" disabled={busy} onClick={() => { if (window.confirm("Confirm that you have inspected the goods and received this delivery?")) void perform(() => buyerApi.confirmDelivery(delivery.id), "Receipt confirmation recorded."); }}>{busy && <Loader2 className="size-4 animate-spin" />}Confirm receipt</Button></div>}{delivery.buyer_confirmed_at && <p className="mt-2 text-xs text-secondary">Receipt confirmed {formatDateTime(delivery.buyer_confirmed_at)}</p>}</div>)}
        {canRequestDelivery && deliveries.length === 0 && <form onSubmit={requestDelivery} className="space-y-3"><p className="text-sm">Request delivery. The backend does not provide a coverage lookup, so request acceptance depends on current operations.</p><Field id="pickup" label="Pickup location">{({ id }) => <Input id={id} value={pickup} onChange={(event) => setPickup(event.target.value)} required maxLength={255} />}</Field><Field id="destination" label="Delivery destination">{({ id }) => <Input id={id} value={destination} onChange={(event) => setDestination(event.target.value)} required maxLength={255} />}</Field><Field id="delivery_cost" label="Estimated delivery charge (SLE)" description="Buyer-paid estimate; enter the amount quoted for this request.">{({ id }) => <Input id={id} type="number" min="0.01" step="0.01" value={deliveryCost} onChange={(event) => setDeliveryCost(event.target.value)} required />}</Field><Button type="submit" disabled={busy}>{busy && <Loader2 className="size-4 animate-spin" />}Request delivery</Button><p className="text-xs leading-5 text-secondary">Submitting creates a delivery request only. It does not contact a transporter or guarantee coverage.</p></form>}
        {!deliveries.length && !canRequestDelivery && <p className="text-sm text-muted-foreground">Delivery can be requested only after the order is paid. No delivery record is available.</p>}
        {deliveries.length > 0 && <p className="text-xs leading-5 text-muted-foreground">Only one delivery request is supported per order. Contact an administrator if the assignment needs to change.</p>}
      </CardContent></Card>
    </div>
    {canCancel && <div className="mt-6 flex justify-end"><Button variant="destructive" disabled={busy} onClick={() => { if (window.confirm("Cancel this order? Reserved stock will be restored by the order service.")) void perform(() => buyerApi.cancelOrder(order.id), "Order cancelled."); }}>Cancel order</Button></div>}
    <Button variant="outline" size="sm" className="mt-5" disabled={busy} onClick={() => { setLoading(true); void load(); }}>{loading ? <Loader2 className="size-4 animate-spin" /> : <RefreshCw className="size-4" />}Refresh</Button>
  </>;
}