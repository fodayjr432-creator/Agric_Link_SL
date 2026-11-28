"use client";
import { useState } from "react";
import { useForm } from "react-hook-form";
import { zodResolver } from "@hookform/resolvers/zod";
import { Loader2, Trash2 } from "lucide-react";
import { Alert, AlertDescription, AlertTitle } from "@/components/ui/alert";
import { Button } from "@/components/ui/button";
import { Dialog, DialogContent, DialogDescription, DialogFooter, DialogHeader, DialogTitle } from "@/components/ui/dialog";
import { Separator } from "@/components/ui/separator";
import { Field } from "@/components/shared/field";
import { Input } from "@/components/ui/input";
import { Textarea } from "@/components/ui/textarea";
import { ApiError, fieldErrorsFromPayload } from "@/lib/api/errors";
import { farmerApi } from "@/lib/farmer/api";
import { productListingSchema, categoryOptions, unitOptions, type ProductListingForm } from "@/lib/farmer/validation";

type ProductFormMode = "create" | "edit";

interface ProductFormProps {
  mode: ProductFormMode;
  listing?: { id: string; product_name?: string; category?: string; quantity_available?: string | number; unit?: string; price_per_unit?: string | number; description?: string; collection_location?: string };
  onSuccess?: () => void;
}

export function ProductForm({ mode, listing, onSuccess }: ProductFormProps) {
  const [rootError, setRootError] = useState<string | null>(null);
  const [confirmOpen, setConfirmOpen] = useState(false);
  const [deleting, setDeleting] = useState(false);
  const form = useForm<ProductListingForm>({
    resolver: zodResolver(productListingSchema),
    defaultValues: {
      product_name: listing?.product_name ?? "",
      category: (listing?.category ?? "") as ProductListingForm["category"],
      quantity_available: listing?.quantity_available != null ? String(listing.quantity_available) : "",
      unit: (listing?.unit ?? "") as ProductListingForm["unit"],
      price_per_unit: listing?.price_per_unit != null ? String(listing.price_per_unit) : "",
      description: listing?.description ?? "",
      collection_location: listing?.collection_location ?? "",
    },
  });
  async function onSubmit(values: ProductListingForm) {
    setRootError(null);
    try {
      if (mode === "create") {
        await farmerApi.createListing(values);
      } else if (listing?.id) {
        await farmerApi.updateListing(listing.id, values);
      }
      onSuccess?.();
    } catch (error) {
      if (error instanceof ApiError && error.status === 401) {
        setRootError("Your session has expired. Please sign in again.");
        return;
      }
      if (error instanceof ApiError) {
        const fields = fieldErrorsFromPayload(error.payload);
        for (const [name, message] of Object.entries(fields)) {
          form.setError(name as keyof ProductListingForm, { message });
        }
        setRootError(Object.keys(fields).length ? "Please correct the highlighted fields." : error.message);
      } else {
        setRootError("The request could not be completed.");
      }
    }
  }

  async function deactivate() {
    if (!listing?.id) return;
    setDeleting(true);
    try {
      await farmerApi.deactivateListing(listing.id);
      setConfirmOpen(false);
      onSuccess?.();
    } catch (error) {
      setDeleting(false);
      if (error instanceof ApiError) {
        setRootError(error.message);
      } else {
        setRootError("Unable to deactivate this listing.");
      }
    }
  }

  const submitLabel = mode === "create" ? "Create listing" : "Save changes";
  const cancelUrl = mode === "create" ? "/dashboard/farmer/listings" : `/dashboard/farmer/listings/${listing?.id}`;

  return <>
    {mode === "edit" && listing?.id && (
      <Dialog open={confirmOpen} onOpenChange={setConfirmOpen}>
        <DialogContent>
          <DialogHeader>
            <DialogTitle>Deactivate listing?</DialogTitle>
            <DialogDescription>Buyers will no longer see this listing.</DialogDescription>
          </DialogHeader>
          <DialogFooter>
            <Button variant="outline" onClick={() => setConfirmOpen(false)}>Cancel</Button>
            <Button variant="destructive" onClick={deactivate} disabled={deleting}>
              {deleting ? <Loader2 aria-hidden="true" className="size-4 animate-spin" /> : <Trash2 aria-hidden="true" className="size-4" />}
              {deleting ? "Deactivating…" : "Deactivate listing"}
            </Button>
          </DialogFooter>
        </DialogContent>
      </Dialog>
    )}
    <form onSubmit={form.handleSubmit(onSubmit)} className="space-y-5" noValidate>
      {rootError && <Alert variant="destructive"><AlertTitle>Unable to save listing</AlertTitle><AlertDescription>{rootError}</AlertDescription></Alert>}
      <Field id="product_name" label="Product name" error={form.formState.errors.product_name?.message}>
        {({ id, describedBy, invalid }) => <Input {...form.register("product_name")} id={id} aria-describedby={describedBy} aria-invalid={invalid} placeholder="e.g. White rice" />}
      </Field>
      <Field id="category" label="Category" error={form.formState.errors.category?.message}>
        {({ id, describedBy, invalid }) => (
          <select {...form.register("category")} id={id} aria-describedby={describedBy} aria-invalid={invalid} className="h-8 w-full rounded-lg border border-border bg-white px-3 text-sm outline-none focus:border-primary focus:ring-2 focus:ring-primary/20 disabled:cursor-not-allowed disabled:bg-input/50 disabled:opacity-50">
            <option value="" disabled>Select a category</option>
            {categoryOptions().map((option) => <option key={option.value} value={option.value}>{option.label}</option>)}
          </select>
        )}
      </Field>
      <div className="grid gap-4 sm:grid-cols-2">
        <Field id="quantity_available" label="Quantity available" description="Enter a non-negative number." error={form.formState.errors.quantity_available?.message}>
          {({ id, describedBy, invalid }) => <Input {...form.register("quantity_available")} id={id} type="number" min="0" step="0.01" aria-describedby={describedBy} aria-invalid={invalid} placeholder="e.g. 100" />}
        </Field>
        <Field id="unit" label="Unit of measurement" error={form.formState.errors.unit?.message}>
          {({ id, describedBy, invalid }) => (
            <select {...form.register("unit")} id={id} aria-describedby={describedBy} aria-invalid={invalid} className="h-8 w-full rounded-lg border border-border bg-white px-3 text-sm outline-none focus:border-primary focus:ring-2 focus:ring-primary/20 disabled:cursor-not-allowed disabled:bg-input/50 disabled:opacity-50">
              <option value="" disabled>Select a unit</option>
              {unitOptions().map((option) => <option key={option.value} value={option.value}>{option.label}</option>)}
            </select>
          )}
        </Field>
      </div>
      <Field id="price_per_unit" label="Price per unit (SLE)" description="Sierra Leonean leone. Must be greater than zero." error={form.formState.errors.price_per_unit?.message}>
        {({ id, describedBy, invalid }) => <Input {...form.register("price_per_unit")} id={id} type="number" min="0" step="0.01" aria-describedby={describedBy} aria-invalid={invalid} placeholder="e.g. 25.00" />}
      </Field>
      <Field id="description" label="Description" error={form.formState.errors.description?.message}>
        {({ id, describedBy, invalid }) => <Textarea {...form.register("description")} id={id} aria-describedby={describedBy} aria-invalid={invalid} placeholder="Tell buyers about your produce." />}
      </Field>
      <Field id="collection_location" label="Collection location" error={form.formState.errors.collection_location?.message}>
        {({ id, describedBy, invalid }) => <Input {...form.register("collection_location")} id={id} aria-describedby={describedBy} aria-invalid={invalid} placeholder="e.g. Kenema market" />}
      </Field>
      <Separator />
      <div className="flex justify-end gap-2">
        <Button asChild type="button" variant="outline"><a href={cancelUrl}>Cancel</a></Button>
        <Button type="submit" disabled={form.formState.isSubmitting}>
          {form.formState.isSubmitting && <Loader2 aria-hidden="true" className="size-4 animate-spin" />}
          {form.formState.isSubmitting ? "Saving…" : submitLabel}
        </Button>
      </div>
    </form>
  </>;
}
