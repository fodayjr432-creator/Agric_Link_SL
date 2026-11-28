import { render, screen, fireEvent, waitFor } from "@testing-library/react";
import { describe, expect, it, vi } from "vitest";
import { ProductForm } from "./product-form";
import { farmerApi } from "@/lib/farmer/api";
import { ApiError } from "@/lib/api/errors";

vi.mock("@/lib/farmer/api", () => ({ farmerApi: { createListing: vi.fn(), updateListing: vi.fn(), deactivateListing: vi.fn() } }));

const baseListing = {
  id: "listing-1",
  product_name: "White rice",
  category: "Grains",
  quantity_available: "100",
  unit: "bags",
  price_per_unit: "25.00",
  description: "Freshly harvested white rice.",
  collection_location: "Kenema market",
};

function fillForm(create = true) {
  fireEvent.change(screen.getByLabelText(/product name/i), { target: { value: "White rice" } });
  fireEvent.change(screen.getByLabelText(/category/i), { target: { value: "Grains" } });
  fireEvent.change(screen.getByLabelText(/quantity available/i), { target: { value: "100" } });
  fireEvent.change(screen.getByLabelText(/unit of measurement/i), { target: { value: "bags" } });
  fireEvent.change(screen.getByLabelText(/price per unit/i), { target: { value: "25.00" } });
  fireEvent.change(screen.getByLabelText(/description/i), { target: { value: "Freshly harvested white rice." } });
  fireEvent.change(screen.getByLabelText(/collection location/i), { target: { value: "Kenema market" } });
  fireEvent.submit(screen.getByRole("button", { name: create ? "Create listing" : "Save changes" }));
}

describe("ProductForm", () => {
  it("creates a listing and calls the API with form values", async () => {
    vi.mocked(farmerApi.createListing).mockResolvedValue(baseListing as never);
    render(<ProductForm mode="create" />);
    fillForm(true);
    await waitFor(() => expect(vi.mocked(farmerApi.createListing)).toHaveBeenCalled());
    const call = vi.mocked(farmerApi.createListing).mock.calls[0][0];
    expect(call.product_name).toBe("White rice");
    expect(call.category).toBe("Grains");
    expect(Number(call.quantity_available)).toBe(100);
    expect(call.unit).toBe("bags");
    expect(Number(call.price_per_unit)).toBe(25);
    expect(call.description).toBe("Freshly harvested white rice.");
    expect(call.collection_location).toBe("Kenema market");
  });

  it("shows field errors when required fields are missing", async () => {
    render(<ProductForm mode="create" />);
    fireEvent.submit(screen.getByRole("button", { name: "Create listing" }));
    await waitFor(() => {
      expect(screen.getByText("Product name is required.")).toBeInTheDocument();
      expect(screen.getByText("Select a category.")).toBeInTheDocument();
      expect(screen.getByText("Description is required.")).toBeInTheDocument();
      expect(screen.getByText("Collection location is required.")).toBeInTheDocument();
    });
  });

  it("updates an existing listing in edit mode", async () => {
    vi.mocked(farmerApi.updateListing).mockResolvedValue(baseListing as never);
    render(<ProductForm mode="edit" listing={baseListing} />);
    fireEvent.change(screen.getByLabelText(/product name/i), { target: { value: "Brown rice" } });
    fireEvent.submit(screen.getByRole("button", { name: "Save changes" }));
    await waitFor(() => expect(vi.mocked(farmerApi.updateListing)).toHaveBeenCalledWith("listing-1", expect.objectContaining({ product_name: "Brown rice" })));
  });

  it("handles API errors honestly without faking success", async () => {
    vi.mocked(farmerApi.createListing).mockRejectedValueOnce(new ApiError(502, "Listings unavailable"));
    render(<ProductForm mode="create" />);
    fillForm(true);
    await waitFor(() => expect(screen.getByText(/Unable to save listing/i)).toBeInTheDocument());
    expect(screen.getByText("Listings unavailable")).toBeInTheDocument();
  });
});
