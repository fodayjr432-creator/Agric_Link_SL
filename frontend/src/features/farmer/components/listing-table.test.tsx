import { render, screen, fireEvent } from "@testing-library/react";
import { describe, expect, it, vi } from "vitest";
import { ListingTable } from "./listing-table";

const listings = [
  {
    id: "listing-1", product_name: "White rice", category: "Grains",
    quantity_available: "100", unit: "bags", price_per_unit: "25.00",
    collection_location: "Kenema market", is_active: true, is_available: true,
    created_at: "2026-11-28T10:00:00Z", farmer_id: "f-1", farmer_username: "farmer1", description: "",
  },
  {
    id: "listing-2", product_name: "Cocoa", category: "Other",
    quantity_available: "0", unit: "kilograms", price_per_unit: "40.00",
    collection_location: "Bo town", is_active: true, is_available: false,
    created_at: "2026-11-27T09:00:00Z", farmer_id: "f-1", farmer_username: "farmer1", description: "",
  },
];

describe("ListingTable", () => {
  it("renders listings and calls onDeactivate when deactivated", () => {
    const onDeactivate = vi.fn();
    render(<ListingTable listings={listings} onToggle={onDeactivate} />);
    expect(screen.getByText("White rice")).toBeInTheDocument();
    expect(screen.getByText("Cocoa")).toBeInTheDocument();
    expect(screen.getAllByText("Available")).toHaveLength(2);
    expect(screen.getAllByText("Out of stock")).toHaveLength(2);
    fireEvent.click(screen.getAllByRole("button", { name: /Deactivate/i })[0]);
    expect(onDeactivate).toHaveBeenCalledWith(listings[0]);
  });

  it("shows empty state when there are no listings", () => {
    render(<ListingTable listings={[]} onToggle={vi.fn()} />);
    expect(screen.getByText("No listings yet")).toBeInTheDocument();
  });
});
