import { describe, expect, it } from "vitest";
import { productListingSchema, type ProductListingForm } from "./validation";

describe("product listing validation", () => {
  it("accepts a valid listing", () => {
    const result = productListingSchema.safeParse({
      product_name: "White rice",
      category: "Grains",
      quantity_available: "100",
      unit: "bags",
      price_per_unit: "25.00",
      description: "Freshly harvested white rice.",
      collection_location: "Kenema market",
    });
    expect(result.success).toBe(true);
  });

  it("rejects missing required fields", () => {
    const result = productListingSchema.safeParse({} as ProductListingForm);
    expect(result.success).toBe(false);
    if (!result.success) {
      expect(result.error.flatten().fieldErrors.product_name).toBeDefined();
      expect(result.error.flatten().fieldErrors.category).toBeDefined();
      expect(result.error.flatten().fieldErrors.description).toBeDefined();
      expect(result.error.flatten().fieldErrors.collection_location).toBeDefined();
    }
  });

  it("rejects negative quantity and non-positive price", () => {
    const badQuantity = productListingSchema.safeParse({
      product_name: "Rice", category: "Grains", quantity_available: "-5", unit: "bags",
      price_per_unit: "25.00", description: "Fresh rice.", collection_location: "Town",
    });
    expect(badQuantity.success).toBe(false);
    const badPrice = productListingSchema.safeParse({
      product_name: "Rice", category: "Grains", quantity_available: "10", unit: "bags",
      price_per_unit: "0", description: "Fresh rice.", collection_location: "Town",
    });
    expect(badPrice.success).toBe(false);
  });

  it("rejects invalid category and unit", () => {
    const badCategory = productListingSchema.safeParse({
      product_name: "Rice", category: "Cement" as never, quantity_available: "10", unit: "bags",
      price_per_unit: "25.00", description: "Fresh rice.", collection_location: "Town",
    });
    expect(badCategory.success).toBe(false);
    const badUnit = productListingSchema.safeParse({
      product_name: "Rice", category: "Grains", quantity_available: "10", unit: "litres" as never,
      price_per_unit: "25.00", description: "Fresh rice.", collection_location: "Town",
    });
    expect(badUnit.success).toBe(false);
  });
});
