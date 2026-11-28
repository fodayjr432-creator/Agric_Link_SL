import { render, screen, waitFor } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { describe, expect, it, vi } from "vitest";
import { adminApi } from "@/lib/admin/api";
import { ApiError } from "@/lib/api/errors";
import { MarketPriceForm } from "./market-price-form";

vi.mock("@/lib/admin/api", () => ({ adminApi: { recordMarketPrice: vi.fn() } }));

describe("MarketPriceForm", () => {
  it("records a validated market price and refreshes the list", async () => {
    const userEventInstance = userEvent.setup();
    const onCreated = vi.fn();
    vi.mocked(adminApi.recordMarketPrice).mockResolvedValue({} as never);
    render(<MarketPriceForm onCreated={onCreated} />);
    await userEventInstance.type(screen.getByLabelText("Product"), "Rice");
    await userEventInstance.type(screen.getByLabelText("Location"), "Kenema");
    await userEventInstance.type(screen.getByLabelText("Price per unit (SLE)"), "5000");
    await userEventInstance.click(screen.getByRole("button", { name: "Record market price" }));
    await waitFor(() => expect(adminApi.recordMarketPrice).toHaveBeenCalledWith({ product_name: "Rice", location: "Kenema", price_per_unit: "5000" }));
    await waitFor(() => expect(onCreated).toHaveBeenCalled());
  });

  it("validates required fields", async () => {
    const userEventInstance = userEvent.setup();
    render(<MarketPriceForm onCreated={() => undefined} />);
    await userEventInstance.click(screen.getByRole("button", { name: "Record market price" }));
    expect(await screen.findByText("Product name is required.")).toBeInTheDocument();
    expect(screen.getByText("Location is required.")).toBeInTheDocument();
    expect(screen.getByText("Price is required.")).toBeInTheDocument();
    expect(adminApi.recordMarketPrice).not.toHaveBeenCalled();
  });

  it("shows backend errors", async () => {
    const userEventInstance = userEvent.setup();
    vi.mocked(adminApi.recordMarketPrice).mockRejectedValue(new ApiError(400, "Invalid price"));
    render(<MarketPriceForm onCreated={() => undefined} />);
    await userEventInstance.type(screen.getByLabelText("Product"), "Rice");
    await userEventInstance.type(screen.getByLabelText("Location"), "Kenema");
    await userEventInstance.type(screen.getByLabelText("Price per unit (SLE)"), "5000");
    await userEventInstance.click(screen.getByRole("button", { name: "Record market price" }));
    expect(await screen.findByText("Invalid price")).toBeInTheDocument();
  });
});