import { render, screen, fireEvent, waitFor } from "@testing-library/react";
import { describe, expect, it, vi, beforeEach } from "vitest";
import { DeliveryWorkspace } from "./delivery-workspace";
import { transporterApi } from "@/lib/transporter/api";
import type { TransporterDelivery } from "@/lib/transporter/types";

vi.mock("@/lib/transporter/api", () => ({ transporterApi: { delivery: vi.fn(), deliveries: vi.fn(), updateDelivery: vi.fn() } }));
vi.mock("next/navigation", () => ({ useRouter: () => ({ refresh: vi.fn() }) }));

function delivery(status: TransporterDelivery["status"]): TransporterDelivery {
  return {
    id: "dlv-1", delivery_reference: "DLV-0001", order_id: "order-1", order_reference: "ORD-0001",
    transporter_id: "t-1", pickup_location: "Bo", destination: "Freetown", status,
    estimated_cost: "150.00", confirmed_at: null, buyer_confirmed_at: null,
    created_at: "2026-11-28T11:00:00Z", updated_at: "2026-11-28T13:00:00Z",
  };
}

beforeEach(() => {
  vi.clearAllMocks();
  window.confirm = vi.fn(() => true);
});

describe("DeliveryWorkspace transitions", () => {
  it("offers only backend-supported actions from Assigned", async () => {
    vi.mocked(transporterApi.delivery).mockResolvedValue(delivery("Assigned"));
    render(<DeliveryWorkspace deliveryId="dlv-1" transporterId="t-1" />);
    expect(await screen.findByRole("button", { name: /schedule pickup/i })).toBeInTheDocument();
    expect(screen.getByRole("button", { name: /mark failed/i })).toBeInTheDocument();
    expect(screen.getByRole("button", { name: /cancel delivery/i })).toBeInTheDocument();
    expect(screen.queryByRole("button", { name: /start transit/i })).not.toBeInTheDocument();
  });

  it("advances Assigned -> Pickup Scheduled via the pickup action", async () => {
    vi.mocked(transporterApi.delivery).mockResolvedValue(delivery("Assigned"));
    vi.mocked(transporterApi.updateDelivery).mockResolvedValue(delivery("Pickup Scheduled"));
    render(<DeliveryWorkspace deliveryId="dlv-1" transporterId="t-1" />);
    fireEvent.click(await screen.findByRole("button", { name: /schedule pickup/i }));
    await waitFor(() => expect(transporterApi.updateDelivery).toHaveBeenCalledWith("dlv-1", "pickup"));
    expect(await screen.findByText(/updated to Pickup Scheduled/i)).toBeInTheDocument();
  });

  it("offers In Transit -> Delivered/Failed only", async () => {
    vi.mocked(transporterApi.delivery).mockResolvedValue(delivery("In Transit"));
    render(<DeliveryWorkspace deliveryId="dlv-1" transporterId="t-1" />);
    expect(await screen.findByRole("button", { name: /mark delivered/i })).toBeInTheDocument();
    expect(screen.getByRole("button", { name: /mark failed/i })).toBeInTheDocument();
    expect(screen.queryByRole("button", { name: /schedule pickup/i })).not.toBeInTheDocument();
    expect(screen.queryByRole("button", { name: /cancel delivery/i })).not.toBeInTheDocument();
  });

  it("shows no further action for a terminal Delivered status", async () => {
    vi.mocked(transporterApi.delivery).mockResolvedValue(delivery("Delivered"));
    render(<DeliveryWorkspace deliveryId="dlv-1" transporterId="t-1" />);
    expect(await screen.findByText(/no further transporter action/i)).toBeInTheDocument();
  });

  it("surfaces an API error when a transition is rejected", async () => {
    vi.mocked(transporterApi.delivery).mockResolvedValue(delivery("Assigned"));
    vi.mocked(transporterApi.updateDelivery).mockRejectedValue(new Error("Invalid delivery status transition"));
    render(<DeliveryWorkspace deliveryId="dlv-1" transporterId="t-1" />);
    fireEvent.click(await screen.findByRole("button", { name: /schedule pickup/i }));
    expect(await screen.findByText("Invalid delivery status transition")).toBeInTheDocument();
  });

  it("displays the delivery status through the shared badge (Delivered)", async () => {
    vi.mocked(transporterApi.delivery).mockResolvedValue(delivery("Delivered"));
    render(<DeliveryWorkspace deliveryId="dlv-1" transporterId="t-1" />);
    expect(await screen.findByText("Delivered")).toBeInTheDocument();
  });

  it("shows the buyer receipt confirmation once the buyer has confirmed", async () => {
    vi.mocked(transporterApi.delivery).mockResolvedValue({ ...delivery("Delivered"), buyer_confirmed_at: "2026-11-28T14:00:00Z" });
    render(<DeliveryWorkspace deliveryId="dlv-1" transporterId="t-1" />);
    expect(await screen.findByText(/Buyer receipt/i)).toBeInTheDocument();
    expect(screen.getByText(/Confirmed/i)).toBeInTheDocument();
  });

  it("does not show a buyer receipt field before the buyer confirms", async () => {
    vi.mocked(transporterApi.delivery).mockResolvedValue(delivery("Delivered"));
    render(<DeliveryWorkspace deliveryId="dlv-1" transporterId="t-1" />);
    await screen.findByText("Delivered");
    expect(screen.queryByText(/Buyer receipt/i)).not.toBeInTheDocument();
  });
});