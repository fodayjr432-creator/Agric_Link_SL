"use client";
import { useState } from "react";
import { Button } from "@/components/ui/button";
import { farmerApi } from "@/lib/farmer/api";
import type { FarmerOrder } from "@/lib/farmer/types";
import { orderIsActionable } from "@/lib/farmer/types";

interface OrderItemActionsProps {
  order: FarmerOrder;
  item: { id: string; listing_name: string; quantity: string; unit_price: string; subtotal: string };
  onDecision: () => void;
}

export function OrderItemActions({ order, item, onDecision }: OrderItemActionsProps) {
  const [pending, setPending] = useState<"accept" | "reject" | null>(null);
  const [error, setError] = useState<string | null>(null);
  const actionable = orderIsActionable(order);

  async function accept() {
    if (!actionable || pending) return;
    setPending("accept");
    setError(null);
    try {
      await farmerApi.acceptOrderItem(order.id, item.id);
      setPending(null);
      onDecision();
    } catch (err) {
      setPending(null);
      setError(err instanceof Error ? err.message : "Unable to accept this item.");
    }
  }

  async function reject() {
    if (!actionable || pending) return;
    setPending("reject");
    setError(null);
    try {
      await farmerApi.rejectOrderItem(order.id, item.id);
      setPending(null);
      onDecision();
    } catch (err) {
      setPending(null);
      setError(err instanceof Error ? err.message : "Unable to reject this item.");
    }
  }

  if (!actionable) return (
    <span className="text-xs text-muted-foreground">Order is no longer open for decisions.</span>
  );
  return (
    <div className="flex flex-col sm:flex-row gap-2">
      {error && <span role="alert" className="text-xs text-destructive">{error}</span>}
      <Button type="button" size="sm" onClick={accept} disabled={pending === "accept"}>
        {pending === "accept" ? "Accepting…" : "Accept"}
      </Button>
      <Button type="button" variant="outline" size="sm" onClick={reject} disabled={pending === "reject"}>
        {pending === "reject" ? "Rejecting…" : "Reject"}
      </Button>
    </div>
  );
}
