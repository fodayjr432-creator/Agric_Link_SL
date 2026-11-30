import { render, screen, fireEvent, waitFor } from "@testing-library/react";
import { describe, expect, it, vi, beforeEach } from "vitest";
import { BuyerOrderDetail } from "./buyer-order-detail";
import { buyerApi } from "@/lib/buyer/api";
import type { BuyerDelivery, BuyerOrder, BuyerPayment } from "@/lib/buyer/types";

vi.mock("@/lib/buyer/api", () => ({
  buyerApi: {
    order: vi.fn(),
    payments: vi.fn(),
    deliveries: vi.fn(),
    initiatePayment: vi.fn(),
    simulatePayment: vi.fn(),
    requestDelivery: vi.fn(),
    confirmDelivery: vi.fn(),
    cancelOrder: vi.fn(),
  },
}));

vi.mock("next/navigation", () => ({ useParams: () => ({ orderId: "order-1" }) }));

const baseOrder: BuyerOrder = {
  id: "order-1", order_reference: "ORD-0001", buyer_id: "b-1", buyer_username: "amina",
  status: "Accepted", subtotal: "1000.00", total_value: "1000.00",
  items: [{ id: "item-1", listing_id: "l-1", listing_name: "Rice", farmer_id: "f-1", quantity: "2", unit_price: "500.00", subtotal: "1000.00" }],
  created_at: "2026-11-28T10:00:00Z", updated_at: "2026-11-28T10:00:00Z",
};

const pendingPayment: BuyerPayment = {
  id: "pay-1", payment_reference: "PAY-0001", order_id: "order-1", order_reference: "ORD-0001",
  amount: "1000.00", method: "Simulation only", status: "Pending", held: false, released: false,
  confirmed_at: null, released_at: null, created_at: "2026-11-28T11:00:00Z", updated_at: "2026-11-28T11:00:00Z",
};

function mockLoaded(order: Partial<BuyerOrder> = {}, payments: BuyerPayment[] = [], deliveries: BuyerDelivery[] = []) {
  vi.mocked(buyerApi.order).mockResolvedValue({ ...baseOrder, ...order } as BuyerOrder);
  vi.mocked(buyerApi.payments).mockResolvedValue(payments);
  vi.mocked(buyerApi.deliveries).mockResolvedValue(deliveries);
}

beforeEach(() => {
  vi.clearAllMocks();
  window.confirm = vi.fn(() => true);
});

describe("BuyerOrderDetail", () => {
  it("loads and renders the real order with accurate status (no Paid rewrite)", async () => {
    mockLoaded({ status: "Paid" });
    render(<BuyerOrderDetail />);
    expect(await screen.findByText("Order ORD-0001")).toBeInTheDocument();
    expect(screen.getByText("Paid")).toBeInTheDocument();
    expect(screen.queryByText(/Payment state recorded/i)).not.toBeInTheDocument();
  });

  it("shows a transaction summary with subtotal and total but no fabricated commission", async () => {
    mockLoaded();
    render(<BuyerOrderDetail />);
    expect(await screen.findByText("Transaction summary")).toBeInTheDocument();
    expect(screen.getByText("Produce subtotal")).toBeInTheDocument();
    expect(screen.getAllByText("SLE 1,000.00").length).toBeGreaterThan(0);
    expect(screen.getByText(/5% commission is paid by the farmer/i)).toBeInTheDocument();
  });

  it("shows a combined Total buyer payment (produce + delivery) when a delivery charge exists", async () => {
    const paidPayment: BuyerPayment = { ...pendingPayment, status: "Successful", confirmed_at: "2026-11-28T12:00:00Z" };
    const delivery: BuyerDelivery = {
      id: "dlv-1", delivery_reference: "DLV-0001", order_id: "order-1", order_reference: "ORD-0001",
      transporter_id: "t-1", pickup_location: "Bo", destination: "Freetown", status: "Delivered",
      estimated_cost: "150.00", confirmed_at: "2026-11-28T13:00:00Z", buyer_confirmed_at: null,
      created_at: "2026-11-28T11:00:00Z", updated_at: "2026-11-28T13:00:00Z",
    };
    mockLoaded({ status: "Delivered", total_value: "1000.00" }, [paidPayment], [delivery]);
    render(<BuyerOrderDetail />);
    expect(await screen.findByText("Total buyer payment (produce + delivery)")).toBeInTheDocument();
    // 1000.00 produce + 150.00 delivery = 1150.00, with no commission added.
    expect(screen.getAllByText("SLE 1,150.00").length).toBeGreaterThan(0);
  });

  it("does not show a combined Total buyer payment before a delivery charge exists", async () => {
    mockLoaded({ status: "Paid" }, [{ ...pendingPayment, status: "Successful", confirmed_at: "2026-11-28T12:00:00Z" }], []);
    render(<BuyerOrderDetail />);
    await screen.findByText("Transaction summary");
    expect(screen.queryByText("Total buyer payment (produce + delivery)")).not.toBeInTheDocument();
  });

  it("initiates a payment simulation only from an accepted order with no payment", async () => {
    mockLoaded({ status: "Accepted" }, [], []);
    vi.mocked(buyerApi.initiatePayment).mockResolvedValue(pendingPayment);
    render(<BuyerOrderDetail />);
    const button = await screen.findByRole("button", { name: /create payment simulation/i });
    fireEvent.click(button);
    await waitFor(() => expect(buyerApi.initiatePayment).toHaveBeenCalledWith("order-1", "1000.00"));
  });

  it("does not offer payment initiation when a payment already exists (duplicate prevention)", async () => {
    mockLoaded({ status: "Payment Pending" }, [pendingPayment], []);
    render(<BuyerOrderDetail />);
    await screen.findByText("PAY-0001");
    expect(screen.queryByRole("button", { name: /create payment simulation/i })).not.toBeInTheDocument();
  });

  it("shows simulate success/failure controls for a pending payment while order is Payment Pending", async () => {
    mockLoaded({ status: "Payment Pending" }, [pendingPayment], []);
    render(<BuyerOrderDetail />);
    expect(await screen.findByRole("button", { name: /simulate success/i })).toBeInTheDocument();
    expect(screen.getByRole("button", { name: /simulate failure/i })).toBeInTheDocument();
  });

  it("shows the accurate payment status colour and a clear Simulated marker (no grey 'Simulation:' badge)", async () => {
    const successful: BuyerPayment = { ...pendingPayment, status: "Successful", confirmed_at: "2026-11-28T12:00:00Z" };
    mockLoaded({ status: "Paid" }, [successful], []);
    render(<BuyerOrderDetail />);
    await screen.findByText("PAY-0001");
    expect(screen.getByText("Successful")).toBeInTheDocument();
    expect(screen.getByText("Simulated")).toBeInTheDocument();
    expect(screen.queryByText(/Simulation: Successful/)).not.toBeInTheDocument();
  });

  it("does not label a non-simulated payment as Simulated", async () => {
    const realPayment: BuyerPayment = { ...pendingPayment, method: "Bank transfer", status: "Successful", confirmed_at: "2026-11-28T12:00:00Z" };
    mockLoaded({ status: "Paid" }, [realPayment], []);
    render(<BuyerOrderDetail />);
    await screen.findByText("PAY-0001");
    expect(screen.getByText("Successful")).toBeInTheDocument();
    expect(screen.queryByText("Simulated")).not.toBeInTheDocument();
  });

  it("handles a simulated failure response from the API", async () => {
    mockLoaded({ status: "Payment Pending" }, [pendingPayment], []);
    vi.mocked(buyerApi.simulatePayment).mockResolvedValue({ ...pendingPayment, status: "Failed" });
    render(<BuyerOrderDetail />);
    fireEvent.click(await screen.findByRole("button", { name: /simulate failure/i }));
    await waitFor(() => expect(buyerApi.simulatePayment).toHaveBeenCalledWith("pay-1", false));
    expect(await screen.findByText(/simulated a failed provider response/i)).toBeInTheDocument();
  });

  it("surfaces an API error when simulation fails", async () => {
    mockLoaded({ status: "Payment Pending" }, [pendingPayment], []);
    vi.mocked(buyerApi.simulatePayment).mockRejectedValue(new Error("Payment already processed"));
    render(<BuyerOrderDetail />);
    fireEvent.click(await screen.findByRole("button", { name: /simulate success/i }));
    expect(await screen.findByText("Payment already processed")).toBeInTheDocument();
  });

  it("allows a delivery request once the order is Paid with a successful payment", async () => {
    const paidPayment: BuyerPayment = { ...pendingPayment, status: "Successful", confirmed_at: "2026-11-28T12:00:00Z" };
    mockLoaded({ status: "Paid" }, [paidPayment], []);
    render(<BuyerOrderDetail />);
    expect(await screen.findByLabelText("Pickup location")).toBeInTheDocument();
    expect(screen.getByLabelText("Delivery destination")).toBeInTheDocument();
  });

  it("submits a delivery request with the entered charge", async () => {
    const paidPayment: BuyerPayment = { ...pendingPayment, status: "Successful", confirmed_at: "2026-11-28T12:00:00Z" };
    mockLoaded({ status: "Paid" }, [paidPayment], []);
    vi.mocked(buyerApi.requestDelivery).mockResolvedValue({} as BuyerDelivery);
    render(<BuyerOrderDetail />);
    fireEvent.change(await screen.findByLabelText("Pickup location"), { target: { value: "Bo market" } });
    fireEvent.change(screen.getByLabelText("Delivery destination"), { target: { value: "Freetown" } });
    fireEvent.change(screen.getByLabelText(/Estimated delivery charge/i), { target: { value: "150" } });
    fireEvent.click(screen.getByRole("button", { name: /request delivery/i }));
    await waitFor(() => expect(buyerApi.requestDelivery).toHaveBeenCalledWith({
      order_id: "order-1", pickup_location: "Bo market", destination: "Freetown", estimated_cost: "150",
    }));
  });

  it("does not offer a delivery request when the order is not paid", async () => {
    mockLoaded({ status: "Accepted" }, [], []);
    render(<BuyerOrderDetail />);
    await screen.findByText("Order ORD-0001");
    expect(screen.queryByLabelText("Pickup location")).not.toBeInTheDocument();
  });

  it("confirms receipt of a delivered order after confirmation", async () => {
    const delivered: BuyerDelivery = {
      id: "dlv-1", delivery_reference: "DLV-0001", order_id: "order-1", order_reference: "ORD-0001",
      transporter_id: "t-1", pickup_location: "Bo", destination: "Freetown", status: "Delivered",
      estimated_cost: "150.00", confirmed_at: "2026-11-28T13:00:00Z", buyer_confirmed_at: null,
      created_at: "2026-11-28T11:00:00Z", updated_at: "2026-11-28T13:00:00Z",
    };
    mockLoaded({ status: "Delivered" }, [{ ...pendingPayment, status: "Successful" }], [delivered]);
    vi.mocked(buyerApi.confirmDelivery).mockResolvedValue({ ...delivered, buyer_confirmed_at: "2026-11-28T14:00:00Z" });
    render(<BuyerOrderDetail />);
    fireEvent.click(await screen.findByRole("button", { name: /confirm receipt/i }));
    await waitFor(() => expect(buyerApi.confirmDelivery).toHaveBeenCalledWith("dlv-1"));
  });

  it("discloses the 24-hour inspection window without a fake countdown", async () => {
    const delivered: BuyerDelivery = {
      id: "dlv-1", delivery_reference: "DLV-0001", order_id: "order-1", order_reference: "ORD-0001",
      transporter_id: "t-1", pickup_location: "Bo", destination: "Freetown", status: "Delivered",
      estimated_cost: "150.00", confirmed_at: "2026-11-28T13:00:00Z", buyer_confirmed_at: null,
      created_at: "2026-11-28T11:00:00Z", updated_at: "2026-11-28T13:00:00Z",
    };
    mockLoaded({ status: "Delivered" }, [{ ...pendingPayment, status: "Successful" }], [delivered]);
    render(<BuyerOrderDetail />);
    expect(await screen.findByText(/24 hours after delivery to inspect/i)).toBeInTheDocument();
  });

  it("shows an error state when the order cannot be loaded", async () => {
    vi.mocked(buyerApi.order).mockRejectedValue(new Error("Order not found"));
    vi.mocked(buyerApi.payments).mockResolvedValue([]);
    vi.mocked(buyerApi.deliveries).mockResolvedValue([]);
    render(<BuyerOrderDetail />);
    expect(await screen.findByText("Order unavailable")).toBeInTheDocument();
  });
});