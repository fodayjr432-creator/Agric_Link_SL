import { z } from "zod";
import type { ProductCategory, MeasurementUnit } from "./types";

export const productListingSchema = z.object({
  product_name: z.string().trim().min(1, "Product name is required.").max(255, "Product name is too long."),
  category: z.enum(["Grains", "Tubers", "Vegetables", "Fruits", "Legumes", "Livestock", "Poultry", "Fish", "Oil Palm", "Cocoa", "Coffee", "Other"], { error: "Select a category." }),
  quantity_available: z.string().trim().min(1, "Quantity is required.").refine((value) => {
    const parsed = Number(value);
    return Number.isFinite(parsed) && parsed >= 0;
  }, "Enter a non-negative quantity."),
  unit: z.enum(["bags", "kilograms", "tonnes", "crates"], { error: "Select a unit of measurement." }),
  price_per_unit: z.string().trim().min(1, "Price is required.").refine((value) => {
    const parsed = Number(value);
    return Number.isFinite(parsed) && parsed > 0;
  }, "Enter an amount greater than zero."),
  description: z.string().trim().min(1, "Description is required.").max(1000, "Description is too long."),
  collection_location: z.string().trim().min(1, "Collection location is required.").max(255, "Collection location is too long."),
});

export type ProductListingForm = z.infer<typeof productListingSchema>;

export function categoryOptions(): { label: string; value: ProductCategory }[] {
  return (["Grains", "Tubers", "Vegetables", "Fruits", "Legumes", "Livestock", "Poultry", "Fish", "Oil Palm", "Cocoa", "Coffee", "Other"] as ProductCategory[]).map((value) => ({ label: value, value }));
}

export function unitOptions(): { label: string; value: MeasurementUnit }[] {
  return (["bags", "kilograms", "tonnes", "crates"] as MeasurementUnit[]).map((value) => ({ label: value.charAt(0).toUpperCase() + value.slice(1), value }));
}
