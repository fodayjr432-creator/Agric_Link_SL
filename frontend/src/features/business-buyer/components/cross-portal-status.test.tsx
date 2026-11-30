import { render, screen } from "@testing-library/react";
import { describe, expect, it, vi } from "vitest";
import { OrderTable as AdminOrderTable } from "@/features/admin/components/order-table";
import { BusinessBuyerOrders } from "@/features/business-buyer/components/business-buyer-orders";
import { StatusBadge } from "@/components/shared/status-badge";
import { buyerApi } from "@/lib/buyer/api";
import type { AdminOrder } from "@/lib/admin/types";
import type { BuyerOrder } from "@/lib/buyer/types";

vi.mock("@/lib/buyer/api", () => ({ buyerApi: { orders: vi.fn() } }));

const statuses = ["Pending", "Accepted", "Payment Pending", "Paid", "Processing", "In Transit", "Delivered", "Completed", "Cancelled", "Rejected"] as const;

const adminOrders: AdminOrder[] = statuses.map((status, index) => ({
  id: `order-${index}`, order_reference: `ORD-000${index}`, buyer_id: "b-1", buyer_username: "amina",
  status, subtotal: "100.00", total_value: "100.00", items: [],
  created_at: "2026-11-28T10:00:00Z", updated_at: "2026-11-28T10:00:00Z",
}));

const buyerOrders: BuyerOrder[] = adminOrders.map((order) => ({ ...order }));

describe("Cross-portal order status consistency", () => {
  it("renders identical backend status strings in the administrator table", () => {
    render(<AdminOrderTable orders={adminOrders} />);
    for (const status of statuses) {
      expect(screen.getAllByText(status).length).toBeGreaterThan(0);
    }
    expect(screen.queryByText(/Payment state recorded/i)).not.toBeInTheDocument();
  });

  it("renders identical backend status strings in the business buyer table", async () => {
    vi.mocked(buyerApi.orders).mockResolvedValue(buyerOrders);
    render(<BusinessBuyerOrders />);
    for (const status of statuses) {
      expect((await screen.findAllByText(status)).length).toBeGreaterThan(0);
    }
    expect(screen.queryByText(/Payment state recorded/i)).not.toBeInTheDocument();
  });
});

const paymentStatuses = ["Pending", "Successful", "Held", "Released", "Failed", "Refunded", "Disputed"] as const;
const deliveryStatuses = ["Pending Assignment", "Assigned", "Pickup Scheduled", "Collected", "In Transit", "Delivered", "Failed", "Cancelled"] as const;

describe("Cross-portal payment and delivery status consistency", () => {
  it("renders every backend payment status verbatim through the shared badge", () => {
    for (const status of paymentStatuses) {
      const { unmount } = render(<StatusBadge status={status} />);
      expect(screen.getByText(status)).toBeInTheDocument();
      unmount();
    }
  });

  it("renders every backend delivery status verbatim through the shared badge", () => {
    for (const status of deliveryStatuses) {
      const { unmount } = render(<StatusBadge status={status} />);
      expect(screen.getByText(status)).toBeInTheDocument();
      unmount();
    }
  });
});