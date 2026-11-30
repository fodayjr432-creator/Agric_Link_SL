import { render, screen, fireEvent, waitFor } from "@testing-library/react";
import { describe, expect, it, vi, beforeEach } from "vitest";
import { PurchaseListingPanel } from "./purchase-listing-panel";
import { authClient } from "@/lib/auth/client";
import { buyerApi } from "@/lib/buyer/api";
import type { AuthenticatedUser } from "@/types/auth";

const push = vi.fn();
vi.mock("next/navigation", () => ({ useRouter: () => ({ push }) }));

vi.mock("@/lib/auth/client", () => ({ authClient: { sessionOrNull: vi.fn() } }));
vi.mock("@/lib/buyer/api", () => ({
  buyerApi: { createOrder: vi.fn(), profile: vi.fn() },
}));

const buyer = { id: "b-1", username: "amina", role: "buyer" } as AuthenticatedUser;
const farmer = { id: "f-1", username: "fatu", role: "farmer" } as AuthenticatedUser;

function mockSession(user: AuthenticatedUser | null) {
  vi.mocked(authClient.sessionOrNull).mockResolvedValue(user);
}

beforeEach(() => {
  vi.clearAllMocks();
});

describe("PurchaseListingPanel", () => {
  it("prompts an unauthenticated visitor to sign in instead of showing the order form", async () => {
    mockSession(null);
    render(<PurchaseListingPanel listingId="l-1" quantityAvailable={100} unit="bags" />);
    expect(await screen.findByText(/sign in with a buyer account/i)).toBeInTheDocument();
    expect(screen.queryByRole("button", { name: /submit order/i })).not.toBeInTheDocument();
  });

  it("does not allow a non-buyer role to place an order", async () => {
    mockSession(farmer);
    render(<PurchaseListingPanel listingId="l-1" quantityAvailable={100} unit="bags" />);
    expect(await screen.findByText(/sign in with a buyer account/i)).toBeInTheDocument();
    expect(screen.queryByRole("button", { name: /submit order/i })).not.toBeInTheDocument();
  });

  it("submits a valid order and routes an individual buyer to the buyer portal", async () => {
    mockSession(buyer);
    vi.mocked(buyerApi.createOrder).mockResolvedValue({ id: "order-1" } as never);
    vi.mocked(buyerApi.profile).mockResolvedValue({ buyer_type: "individual" } as never);
    render(<PurchaseListingPanel listingId="l-1" quantityAvailable={100} unit="bags" />);
    fireEvent.change(await screen.findByLabelText(/quantity \(bags\)/i), { target: { value: "5" } });
    fireEvent.click(screen.getByRole("button", { name: /submit order/i }));
    await waitFor(() => expect(buyerApi.createOrder).toHaveBeenCalledWith("l-1", 5));
    await waitFor(() => expect(push).toHaveBeenCalledWith("/dashboard/buyer/orders/order-1"));
  });

  it("routes a business buyer to the business buyer portal", async () => {
    mockSession(buyer);
    vi.mocked(buyerApi.createOrder).mockResolvedValue({ id: "order-9" } as never);
    vi.mocked(buyerApi.profile).mockResolvedValue({ buyer_type: "business" } as never);
    render(<PurchaseListingPanel listingId="l-1" quantityAvailable={100} unit="bags" />);
    fireEvent.change(await screen.findByLabelText(/quantity \(bags\)/i), { target: { value: "2" } });
    fireEvent.click(screen.getByRole("button", { name: /submit order/i }));
    await waitFor(() => expect(push).toHaveBeenCalledWith("/dashboard/business-buyer/orders/order-9"));
  });

  it("rejects a quantity above the available stock without calling the API", async () => {
    mockSession(buyer);
    render(<PurchaseListingPanel listingId="l-1" quantityAvailable={10} unit="bags" />);
    fireEvent.change(await screen.findByLabelText(/quantity \(bags\)/i), { target: { value: "50" } });
    fireEvent.submit(screen.getByRole("button", { name: /submit order/i }).closest("form")!);
    expect(await screen.findByText(/no more than 10 bags/i)).toBeInTheDocument();
    expect(buyerApi.createOrder).not.toHaveBeenCalled();
  });

  it("rejects a non-positive quantity without calling the API", async () => {
    mockSession(buyer);
    render(<PurchaseListingPanel listingId="l-1" quantityAvailable={10} unit="bags" />);
    fireEvent.change(await screen.findByLabelText(/quantity \(bags\)/i), { target: { value: "0" } });
    fireEvent.submit(screen.getByRole("button", { name: /submit order/i }).closest("form")!);
    expect(await screen.findByText(/greater than zero/i)).toBeInTheDocument();
    expect(buyerApi.createOrder).not.toHaveBeenCalled();
  });

  it("surfaces the API error message when order creation fails", async () => {
    mockSession(buyer);
    vi.mocked(buyerApi.createOrder).mockRejectedValue(new Error("Insufficient stock"));
    render(<PurchaseListingPanel listingId="l-1" quantityAvailable={100} unit="bags" />);
    fireEvent.change(await screen.findByLabelText(/quantity \(bags\)/i), { target: { value: "5" } });
    fireEvent.click(screen.getByRole("button", { name: /submit order/i }));
    expect(await screen.findByText("Insufficient stock")).toBeInTheDocument();
    expect(push).not.toHaveBeenCalled();
  });

  it("disables submission when the listing has no available stock", async () => {
    mockSession(buyer);
    render(<PurchaseListingPanel listingId="l-1" quantityAvailable={0} unit="bags" />);
    expect(await screen.findByRole("button", { name: /submit order/i })).toBeDisabled();
  });
});