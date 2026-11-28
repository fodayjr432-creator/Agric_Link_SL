import { render, screen } from "@testing-library/react";
import { describe, expect, it, vi } from "vitest";
import { FarmerDashboard } from "./farmer-dashboard";
import { farmerApi } from "@/lib/farmer/api";

vi.mock("@/lib/farmer/api", () => ({ farmerApi: { listings: vi.fn(), orders: vi.fn() } }));

const listings = [
  { id: "l-1", product_name: "Rice", category: "Grains", quantity_available: "50", unit: "bags",
    price_per_unit: "20.00", description: "", collection_location: "Town", is_active: true, is_available: true,
    created_at: "2026-11-28T10:00:00Z", updated_at: "2026-11-28T10:00:00Z", farmer_id: "f-1", farmer_username: "farmer1" },
  { id: "l-2", product_name: "Cocoa", category: "Other", quantity_available: "0", unit: "kilograms",
    price_per_unit: "40.00", description: "", collection_location: "Town", is_active: true, is_available: false,
    created_at: "2026-11-27T10:00:00Z", updated_at: "2026-11-27T10:00:00Z", farmer_id: "f-1", farmer_username: "farmer1" },
  { id: "l-3", product_name: "Maize", category: "Grains", quantity_available: "20", unit: "bags",
    price_per_unit: "15.00", description: "", collection_location: "Town", is_active: false, is_available: false,
    created_at: "2026-11-26T10:00:00Z", updated_at: "2026-11-26T10:00:00Z", farmer_id: "f-1", farmer_username: "farmer1" },
];

const orders = [
  { id: "o-1", order_reference: "ORD-001", buyer_id: "b-1", buyer_username: "buyer1", status: "Pending",
    subtotal: "100.00", total_value: "100.00", items: [], created_at: "2026-11-28T11:00:00Z", updated_at: "2026-11-28T11:00:00Z" },
  { id: "o-2", order_reference: "ORD-002", buyer_id: "b-2", buyer_username: "buyer2", status: "Completed",
    subtotal: "200.00", total_value: "200.00", items: [], created_at: "2026-11-27T11:00:00Z", updated_at: "2026-11-27T11:00:00Z" },
];

describe("FarmerDashboard", () => {
  it("renders real statistics computed from listings and orders", async () => {
    vi.mocked(farmerApi.listings).mockResolvedValue(listings as never);
    vi.mocked(farmerApi.orders).mockResolvedValue(orders as never);
    render(<FarmerDashboard />);
    expect(await screen.findByText("Total listings")).toBeInTheDocument();
    expect(screen.getByText("3")).toBeInTheDocument();
    expect(screen.getByText("Active listings")).toBeInTheDocument();
    expect(screen.getAllByText("2")).toHaveLength(2);
    expect(screen.getByText("Unavailable listings")).toBeInTheDocument();
    expect(screen.getAllByText("2")).toHaveLength(2);
    expect(screen.getByText("Pending orders")).toBeInTheDocument();
    expect(screen.getByText("1")).toBeInTheDocument();
    expect(screen.queryByText("White rice")).not.toBeInTheDocument();
    expect(screen.getByText("Rice")).toBeInTheDocument();
  });

  it("shows an error state when the backend fails", async () => {
    vi.mocked(farmerApi.listings).mockRejectedValue(new Error("Listings unavailable"));
    vi.mocked(farmerApi.orders).mockResolvedValue([] as never);
    render(<FarmerDashboard />);
    expect(await screen.findByText("Listings unavailable")).toBeInTheDocument();
  });
});
