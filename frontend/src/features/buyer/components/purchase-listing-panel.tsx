"use client";
import Link from "next/link";
import { useEffect, useState } from "react";
import { useRouter } from "next/navigation";
import { Loader2 } from "lucide-react";
import { Alert, AlertDescription, AlertTitle } from "@/components/ui/alert";
import { Button } from "@/components/ui/button";
import { Field } from "@/components/shared/field";
import { Input } from "@/components/ui/input";
import { authClient } from "@/lib/auth/client";
import { buyerApi } from "@/lib/buyer/api";
import type { AuthenticatedUser } from "@/types/auth";

export function PurchaseListingPanel({ listingId, quantityAvailable, unit }: { listingId: string; quantityAvailable: number; unit: string }) {
  const router = useRouter();
  const [user, setUser] = useState<AuthenticatedUser | null>(null);
  const [checking, setChecking] = useState(true);
  const [quantity, setQuantity] = useState("1");
  const [submitting, setSubmitting] = useState(false);
  const [error, setError] = useState<string | null>(null);
  useEffect(() => { let current = true; authClient.sessionOrNull().then((value) => { if (current) setUser(value); }).catch((cause: unknown) => { if (current) setError(cause instanceof Error ? cause.message : "Unable to verify your session."); }).finally(() => { if (current) setChecking(false); }); return () => { current = false; }; }, []);
  async function placeOrder(event: React.FormEvent<HTMLFormElement>) {
    event.preventDefault();
    const amount = Number(quantity);
    if (!Number.isFinite(amount) || amount <= 0 || amount > quantityAvailable) { setError(`Enter a quantity greater than zero and no more than ${quantityAvailable} ${unit}.`); return; }
    setSubmitting(true); setError(null);
    try {
      const order = await buyerApi.createOrder(listingId, amount);
      const profile = await buyerApi.profile().catch(() => null);
      router.push(`${profile?.buyer_type === "business" ? "/dashboard/business-buyer" : "/dashboard/buyer"}/orders/${order.id}`);
    }
    catch (cause) { setError(cause instanceof Error ? cause.message : "Unable to place this order."); }
    finally { setSubmitting(false); }
  }
  if (checking) return <div className="mt-6 rounded-2xl border bg-white p-6 text-sm text-muted-foreground"><Loader2 className="mr-2 inline size-4 animate-spin" />Checking your account…</div>;
  if (!user || user.role !== "buyer") return <div className="mt-6 rounded-2xl border border-border bg-white p-6"><h2 className="font-bold">Order this produce</h2><p className="mt-1 text-sm text-secondary">Sign in with a buyer account to submit an order.</p><div className="mt-4 flex gap-3"><Button asChild><Link href="/login">Sign in</Link></Button><Button asChild variant="outline"><Link href="/register">Create buyer account</Link></Button></div></div>;
  return <form onSubmit={placeOrder} className="mt-6 space-y-4 rounded-2xl border border-border bg-white p-6">
    <div><h2 className="font-bold">Place an order</h2><p className="mt-1 text-sm text-secondary">The farmer must accept your order before payment can be started.</p></div>
    {error && <Alert variant="destructive"><AlertTitle>Unable to place order</AlertTitle><AlertDescription>{error}</AlertDescription></Alert>}
    <Field id="purchase_quantity" label={`Quantity (${unit})`} description={`Available now: ${quantityAvailable} ${unit}. Stock is rechecked by the order service.`}>{({ id, describedBy }) => <Input id={id} aria-describedby={describedBy} type="number" min="0.01" max={quantityAvailable} step="0.01" value={quantity} onChange={(event) => setQuantity(event.target.value)} />}</Field>
    <Button type="submit" disabled={submitting || quantityAvailable <= 0}>{submitting && <Loader2 className="size-4 animate-spin" />}{submitting ? "Submitting order…" : "Submit order"}</Button>
    <p className="text-xs leading-5 text-secondary">Submitting creates a pending order and reserves the requested stock. It does not charge you.</p>
  </form>;
}
