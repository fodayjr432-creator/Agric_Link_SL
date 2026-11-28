"use client";
import { useState } from "react";
import { useForm } from "react-hook-form";
import { zodResolver } from "@hookform/resolvers/zod";
import { Loader2 } from "lucide-react";
import { Alert, AlertDescription, AlertTitle } from "@/components/ui/alert";
import { Button } from "@/components/ui/button";
import { Field } from "@/components/shared/field";
import { Input } from "@/components/ui/input";
import { ApiError, fieldErrorsFromPayload } from "@/lib/api/errors";
import { adminApi } from "@/lib/admin/api";
import { marketPriceSchema, type MarketPriceForm } from "@/lib/admin/validation";

export function MarketPriceForm({ onCreated }: { onCreated: () => void }) {
  const [rootError, setRootError] = useState<string | null>(null);
  const form = useForm<MarketPriceForm>({
    resolver: zodResolver(marketPriceSchema),
    defaultValues: { product_name: "", location: "", price_per_unit: "" },
  });
  const isSubmitting = form.formState.isSubmitting;

  async function onSubmit(values: MarketPriceForm) {
    if (isSubmitting) return;
    setRootError(null);
    try {
      await adminApi.recordMarketPrice(values);
      form.reset();
      onCreated();
    } catch (error) {
      if (error instanceof ApiError) {
        const fields = fieldErrorsFromPayload(error.payload);
        for (const [name, message] of Object.entries(fields)) {
          form.setError(name as keyof MarketPriceForm, { message });
        }
        setRootError(Object.keys(fields).length ? "Please correct the highlighted fields." : error.message);
      } else {
        setRootError("Unable to record this market price.");
      }
    }
  }

  return <form onSubmit={form.handleSubmit(onSubmit)} className="space-y-4" noValidate>
    {rootError && <Alert variant="destructive"><AlertTitle>Unable to record price</AlertTitle><AlertDescription>{rootError}</AlertDescription></Alert>}
    <div className="grid gap-4 sm:grid-cols-3">
      <Field id="product_name" label="Product" error={form.formState.errors.product_name?.message}>
        {({ id, describedBy, invalid }) => <Input {...form.register("product_name")} id={id} aria-describedby={describedBy} aria-invalid={invalid} placeholder="e.g. Rice" />}
      </Field>
      <Field id="location" label="Location" error={form.formState.errors.location?.message}>
        {({ id, describedBy, invalid }) => <Input {...form.register("location")} id={id} aria-describedby={describedBy} aria-invalid={invalid} placeholder="e.g. Kenema" />}
      </Field>
      <Field id="price_per_unit" label="Price per unit (SLE)" error={form.formState.errors.price_per_unit?.message}>
        {({ id, describedBy, invalid }) => <Input {...form.register("price_per_unit")} id={id} type="number" min="0" step="0.01" aria-describedby={describedBy} aria-invalid={invalid} placeholder="e.g. 5000.00" />}
      </Field>
    </div>
    <Button type="submit" disabled={isSubmitting}>
      {isSubmitting && <Loader2 aria-hidden="true" className="size-4 animate-spin" />}
      {isSubmitting ? "Recording..." : "Record market price"}
    </Button>
  </form>;
}