import { render, screen } from "@testing-library/react";
import { describe, expect, it, vi, beforeEach } from "vitest";
import { BuyerDashboard } from "./buyer-dashboard";
import { buyerApi } from "@/lib/buyer/api";
import type { BuyerOrder } from "@/lib/buyer/types";

vi.mock("@/lib/buyer/api", () => ({ buyerApi: { orders: vi.fn() } }));

function order(partial: Partial<BuyerOrder>): BuyerOrder {
  return {
    id: "order-1",
    order_reference: "ORD-0001",
    buyer_id: "b-1",
    buyer_username: "amina",
    status: "Pending",
    subtotal: "1000.00",
    total_value: "1000.00",
    items: [],
    created_at: "2026-11-28T10:00:00Z",
    updated_at: "2026-11-28T10:00:00Z",
    ...partial,
  };
}

beforeEach(() => {
  vi.clearAllMocks();
});

describe("BuyerDashboard", () => {
  it("shows order statistics and recent orders from the backend", async () => {
    vi.mocked(buyerApi.orders).mockResolvedValue([
      order({ id: "o1", order_reference: "ORD-0001", status: "Pending" }),
      order({ id: "o2", order_reference: "ORD-0002", status: "Completed" }),
    ]);
    render(<BuyerDashboard />);
    expect(await screen.findByText("ORD-0001")).toBeInTheDocument();
    expect(screen.getByText("ORD-0002")).toBeInTheDocument();
    expect(screen.getAllByText("All orders").length).toBeGreaterThan(0);
    expect(screen.getAllByText("Completed").length).toBeGreaterThan(0);
  });

  it("shows an empty state when the buyer has no orders", async () => {
    vi.mocked(buyerApi.orders).mockResolvedValue([]);
    render(<BuyerDashboard />);
    expect(await screen.findByText("No orders yet")).toBeInTheDocument();
  });

  it("shows an error state when orders cannot be loaded", async () => {
    vi.mocked(buyerApi.orders).mockRejectedValue(new Error("Orders unavailable"));
    render(<BuyerDashboard />);
    expect(await screen.findByText("Buyer overview unavailable")).toBeInTheDocument();
    expect(screen.getByText("Orders unavailable")).toBeInTheDocument();
  });
});