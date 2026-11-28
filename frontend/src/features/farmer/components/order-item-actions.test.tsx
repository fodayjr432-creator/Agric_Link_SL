import { render, screen, fireEvent, waitFor } from "@testing-library/react";
import { describe, expect, it, vi } from "vitest";
import { OrderItemActions } from "./order-item-actions";
import { farmerApi } from "@/lib/farmer/api";

vi.mock("@/lib/farmer/api", () => ({ farmerApi: { acceptOrderItem: vi.fn(), rejectOrderItem: vi.fn() } }));

const order = { id: "order-1", order_reference: "ORD-001", status: "Pending" } as unknown as import("@/lib/farmer/types").FarmerOrder;
const item = { id: "item-1", listing_name: "White rice", quantity: "10", unit_price: "20.00", subtotal: "200.00", farmer_id: "f-1" } as never;

describe("OrderItemActions", () => {
  it("accepts an item and notifies the parent", async () => {
    vi.mocked(farmerApi.acceptOrderItem).mockResolvedValue(undefined as never);
    const onDecision = vi.fn();
    render(<OrderItemActions order={order} item={item} onDecision={onDecision} />);
    fireEvent.click(screen.getByRole("button", { name: /^Accept$/ }));
    await waitFor(() => expect(vi.mocked(farmerApi.acceptOrderItem)).toHaveBeenCalledWith("order-1", "item-1"));
    expect(onDecision).toHaveBeenCalled();
  });

  it("rejects an item and notifies the parent", async () => {
    vi.mocked(farmerApi.rejectOrderItem).mockResolvedValue(undefined as never);
    const onDecision = vi.fn();
    render(<OrderItemActions order={order} item={item} onDecision={onDecision} />);
    fireEvent.click(screen.getByRole("button", { name: /^Reject$/ }));
    await waitFor(() => expect(vi.mocked(farmerApi.rejectOrderItem)).toHaveBeenCalledWith("order-1", "item-1"));
    expect(onDecision).toHaveBeenCalled();
  });

  it("shows the API error honestly when a decision fails", async () => {
    vi.mocked(farmerApi.acceptOrderItem).mockRejectedValue(new Error("Item cannot be accepted"));
    render(<OrderItemActions order={order} item={item} onDecision={vi.fn()} />);
    fireEvent.click(screen.getByRole("button", { name: /^Accept$/ }));
    await waitFor(() => expect(screen.getByText("Item cannot be accepted")).toBeInTheDocument());
  });

  it("does not offer decisions on orders that are no longer pending", () => {
    render(<OrderItemActions order={{ ...order, status: "Completed" } as never} item={item} onDecision={vi.fn()} />);
    expect(screen.queryByRole("button", { name: /^Accept$/ })).not.toBeInTheDocument();
    expect(screen.getByText(/no longer open for decisions/)).toBeInTheDocument();
  });
});
