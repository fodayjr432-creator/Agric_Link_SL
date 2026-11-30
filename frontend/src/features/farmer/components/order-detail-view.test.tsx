import { render, screen } from "@testing-library/react";
import { describe, expect, it, vi } from "vitest";
import { OrderDetailView } from "./order-detail-view";
import { farmerApi } from "@/lib/farmer/api";
import type { FarmerOrder } from "@/lib/farmer/types";

vi.mock("@/lib/farmer/api", () => ({
  farmerApi: { order: vi.fn(), acceptOrderItem: vi.fn(), rejectOrderItem: vi.fn() },
}));

const baseOrder: FarmerOrder = {
  id: "order-1",
  order_reference: "ORD-0001",
  buyer_id: "b-1",
  buyer_username: "amina",
  status: "Pending",
  subtotal: "1000.00",
  total_value: "1000.00",
  items: [
    { id: "item-1", listing_id: "l-1", listing_name: "Rice", farmer_id: "f-1", quantity: "2", unit_price: "500.00", subtotal: "1000.00" },
    { id: "item-2", listing_id: "l-2", listing_name: "Beans", farmer_id: "f-2", quantity: "1", unit_price: "100.00", subtotal: "100.00" },
  ],
  created_at: "2026-11-28T10:00:00Z",
  updated_at: "2026-11-28T10:00:00Z",
};

function mockOrder(order: Partial<FarmerOrder> = {}) {
  vi.mocked(farmerApi.order).mockResolvedValue({ ...baseOrder, ...order } as FarmerOrder);
}

describe("Farmer OrderDetailView", () => {
  it("renders the real order, items and totals", async () => {
    mockOrder();
    render(<OrderDetailView orderId="order-1" currentUserId="f-1" />);
    expect(await screen.findByText("Order ORD-0001")).toBeInTheDocument();
    expect(screen.getByText("Rice")).toBeInTheDocument();
    expect(screen.getByText("Beans")).toBeInTheDocument();
    expect(screen.getAllByText("SLE 1,000.00").length).toBeGreaterThan(0);
  });

  it("discloses the 5% farmer-paid commission without fabricating an amount", async () => {
    mockOrder();
    render(<OrderDetailView orderId="order-1" currentUserId="f-1" />);
    await screen.findByText("Transaction summary");
    expect(screen.getByText(/5% commission, paid by the farmer/i)).toBeInTheDocument();
    expect(screen.getByText(/not shown because the backend does not yet calculate or return them/i)).toBeInTheDocument();
  });

  it("invites a decision while the order is Pending", async () => {
    mockOrder({ status: "Pending" });
    render(<OrderDetailView orderId="order-1" currentUserId="f-1" />);
    expect(await screen.findByText(/accept or reject each of your items below/i)).toBeInTheDocument();
  });

  it("states the order is no longer awaiting a decision once it moves past Pending", async () => {
    mockOrder({ status: "Paid" });
    render(<OrderDetailView orderId="order-1" currentUserId="f-1" />);
    expect(await screen.findByText(/no longer awaiting your decision/i)).toBeInTheDocument();
    expect(screen.queryByText(/accept or reject each of your items below/i)).not.toBeInTheDocument();
  });

  it("only offers accept/reject controls for the current farmer's own items", async () => {
    mockOrder();
    render(<OrderDetailView orderId="order-1" currentUserId="f-1" />);
    await screen.findByText("Order ORD-0001");
    expect(screen.getByText(/another farmer's item/i)).toBeInTheDocument();
    expect(screen.getAllByRole("button", { name: /^Accept$/ }).length).toBe(1);
  });

  it("shows an error state when the order cannot be loaded", async () => {
    vi.mocked(farmerApi.order).mockRejectedValue(new Error("Order not found"));
    render(<OrderDetailView orderId="missing" currentUserId="f-1" />);
    expect(await screen.findByText("Unable to load order")).toBeInTheDocument();
    expect(screen.getByText("Order not found")).toBeInTheDocument();
  });
});