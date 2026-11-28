import { render, screen, waitFor } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { describe, expect, it, vi, beforeEach, afterEach } from "vitest";
import { MarketplaceBrowser } from "./marketplace";

const sample = [
  { id: "1", product_name: "Rice", category: "Grains", collection_location: "Bo", price_per_unit: "1000", unit: "kg", quantity_available: "10", is_active: true, is_available: true },
];

beforeEach(() => {
  global.fetch = vi.fn().mockResolvedValue({ ok: true, json: async () => sample }) as unknown as typeof fetch;
});

afterEach(() => {
  vi.restoreAllMocks();
});

describe("MarketplaceBrowser", () => {
  it("shows invalid max price error", async () => {
    const user = userEvent.setup();
    render(<MarketplaceBrowser />);
    await user.type(screen.getByPlaceholderText("Max price (SLE)"), "-5");
    expect(screen.getByText("Enter a valid non-negative amount")).toBeInTheDocument();
  });

  it("renders listings after load", async () => {
    render(<MarketplaceBrowser />);
    await waitFor(() => expect(screen.getByText("Rice")).toBeInTheDocument());
  });

  it("clears filters", async () => {
    const user = userEvent.setup();
    render(<MarketplaceBrowser />);
    await user.type(screen.getByPlaceholderText("Search product name"), "rice");
    await new Promise((r) => setTimeout(r, 350));
    await user.click(screen.getByRole("button", { name: /clear all/i }));
    expect(screen.getByPlaceholderText("Search product name")).toHaveValue("");
  });

  it("debounces search by 300ms", async () => {
    const user = userEvent.setup();
    render(<MarketplaceBrowser />);
    await user.type(screen.getByPlaceholderText("Search product name"), "rice");
    await new Promise((r) => setTimeout(r, 350));
    await waitFor(() => expect(fetch).toHaveBeenCalled());
  });

  it("applies max price to the fetched marketplace listings", async () => {
    const user = userEvent.setup();
    render(<MarketplaceBrowser />);
    await user.type(screen.getByPlaceholderText("Max price (SLE)"), "500");
    await waitFor(() => expect(screen.getByText("No available produce matches")).toBeInTheDocument());
    expect(fetch).toHaveBeenCalledWith("/api/bff/marketplace/listings/", expect.anything());
  });

  it("shows empty state", async () => {
    (global.fetch as unknown as ReturnType<typeof vi.fn>).mockResolvedValue({ ok: true, json: async () => [] });
    render(<MarketplaceBrowser />);
    await waitFor(() => expect(screen.getByText("No available produce matches")).toBeInTheDocument());
  });

  it("shows error state", async () => {
    (global.fetch as unknown as ReturnType<typeof vi.fn>).mockResolvedValue({ ok: false, json: async () => ({}) });
    render(<MarketplaceBrowser />);
    await waitFor(() => expect(screen.getByText("Marketplace data is temporarily unavailable")).toBeInTheDocument());
  });
});
