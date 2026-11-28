import { render, screen } from "@testing-library/react";
import { describe, expect, it, vi } from "vitest";
import { adminApi } from "@/lib/admin/api";
import { OrderDetailView } from "./order-detail-view";
import type { AdminOrder } from "@/lib/admin/types";

vi.mock("@/lib/admin/api", () => ({ adminApi: { order: vi.fn() } }));

const order: AdminOrder = {
  id: "order-1", order_reference: "ORD-0001", buyer_id: "buyer-1", buyer_username: "amina",
  status: "Paid", subtotal: "1000.00", total_value: "1200.00",
  items: [{ id: "item-1", listing_id: "listing-1", listing_name: "Rice", farmer_id: "farmer-1", quantity: "2", unit_price: "500.00", subtotal: "1000.00" }],
  created_at: "2026-11-28T10:00:00Z", updated_at: "2026-11-28T10:00:00Z",
};

describe("OrderDetailView", () => {
  it("renders real order and item data", async () => {
    vi.mocked(adminApi.order).mockResolvedValue(order);
    render(<OrderDetailView orderId="order-1" />);
    expect(await screen.findByText("Order ORD-0001")).toBeInTheDocument();
    expect(screen.getByText("amina")).toBeInTheDocument();
    expect(screen.getByText("Rice")).toBeInTheDocument();
    expect(screen.getByText("SLE 1,200.00")).toBeInTheDocument();
    expect(screen.getByText("farmer-1")).toBeInTheDocument();
  });

  it("shows an error state when the order cannot be loaded", async () => {
    vi.mocked(adminApi.order).mockRejectedValue(new Error("Order not found"));
    render(<OrderDetailView orderId="missing" />);
    expect(await screen.findByText("Unable to load order")).toBeInTheDocument();
    expect(screen.getByText("Order not found")).toBeInTheDocument();
  });
});