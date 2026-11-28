import { render, screen } from "@testing-library/react";
import { describe, expect, it } from "vitest";
import { OrderTable } from "./order-table";
import type { AdminOrder } from "@/lib/admin/types";

const order: AdminOrder = {
  id: "order-1", order_reference: "ORD-0001", buyer_id: "buyer-1", buyer_username: "amina",
  status: "Pending", subtotal: "1000.00", total_value: "1200.00", items: [],
  created_at: "2026-11-28T10:00:00Z", updated_at: "2026-11-28T10:00:00Z",
};

describe("OrderTable", () => {
  it("renders real order data and a detail link", () => {
    render(<OrderTable orders={[order]} />);
    expect(screen.getByText("ORD-0001")).toBeInTheDocument();
    expect(screen.getByText("amina")).toBeInTheDocument();
    expect(screen.getByText("Pending")).toBeInTheDocument();
    expect(screen.getByText("SLE 1,200.00")).toBeInTheDocument();
    expect(screen.getByRole("link", { name: "View" })).toHaveAttribute("href", "/dashboard/administrator/orders/order-1");
  });

  it("shows an empty state when no orders are returned", () => {
    render(<OrderTable orders={[]} />);
    expect(screen.getByText("No orders found")).toBeInTheDocument();
  });
});