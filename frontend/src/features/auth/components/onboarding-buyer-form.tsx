"use client";
import { useState } from "react";
import { useRouter } from "next/navigation";
import { useForm, useWatch } from "react-hook-form";
import { zodResolver } from "@hookform/resolvers/zod";
import { Loader2 } from "lucide-react";
import { Alert, AlertDescription, AlertTitle } from "@/components/ui/alert";
import { Button } from "@/components/ui/button";
import { Field } from "@/components/shared/field";
import { Input } from "@/components/ui/input";
import { browserApiRequest } from "@/lib/api/browser";
import { ApiError, fieldErrorsFromPayload } from "@/lib/api/errors";
import { businessBuyerDashboardPath, dashboardPath, loginPath } from "@/lib/auth/routing";
import { buyerProfileSchema, type BuyerProfileForm } from "@/lib/auth/validation";
import type { BuyerProfile } from "@/types/auth";

export function OnboardingBuyerForm({ initialProfile }: { initialProfile: BuyerProfile | null }) {
  const router = useRouter();
  const [rootError, setRootError] = useState<string | null>(null);
  const form = useForm<BuyerProfileForm>({
    resolver: zodResolver(buyerProfileSchema),
    defaultValues: {
      buyer_type: initialProfile?.buyer_type ?? "individual",
      business_name: initialProfile?.business_name ?? "",
    },
  });
  const buyerType = useWatch({ control: form.control, name: "buyer_type" });
  const isSubmitting = form.formState.isSubmitting;

  async function onSubmit(values: BuyerProfileForm) {
    if (isSubmitting) return;
    setRootError(null);
    try {
      const profile = await browserApiRequest<BuyerProfile>("/buyers/profile", {
        method: "POST",
        body: JSON.stringify({
          buyer_type: values.buyer_type,
          business_name: values.buyer_type === "business" ? values.business_name : "",
        }),
      });
      router.replace(profile.buyer_type === "business" ? businessBuyerDashboardPath() : dashboardPath("buyer"));
      router.refresh();
    } catch (error) {
      if (error instanceof ApiError && error.status === 401) {
        router.replace(loginPath("expired"));
        router.refresh();
        return;
      }
      if (error instanceof ApiError) {
        const fields = fieldErrorsFromPayload(error.payload);
        for (const [name, message] of Object.entries(fields)) {
          form.setError(name as keyof BuyerProfileForm, { message });
        }
        setRootError(Object.keys(fields).length ? "Please correct the highlighted fields." : error.message);
      } else {
        setRootError("The request could not be completed.");
      }
    }
  }

  return <form onSubmit={form.handleSubmit(onSubmit)} className="space-y-5" noValidate>
    {rootError && <Alert variant="destructive"><AlertTitle>Unable to save buyer profile</AlertTitle><AlertDescription>{rootError}</AlertDescription></Alert>}
    <Field id="buyer_type" label="Buyer type" error={form.formState.errors.buyer_type?.message}>
      {({ id, describedBy, invalid }) => <select {...form.register("buyer_type")} id={id} aria-describedby={describedBy} aria-invalid={invalid} className="h-8 w-full rounded-lg border border-input bg-transparent px-2.5 py-1 text-base outline-none transition-colors focus-visible:border-ring focus-visible:ring-3 focus-visible:ring-ring/50 md:text-sm">
        <option value="individual">Individual buyer</option>
        <option value="business">Business buyer</option>
      </select>}
    </Field>
    {buyerType === "business" && <Field id="business_name" label="Business name" description="Required for a business buyer." error={form.formState.errors.business_name?.message}>
      {({ id, describedBy, invalid }) => <Input {...form.register("business_name")} id={id} aria-describedby={describedBy} aria-invalid={invalid} placeholder="e.g. AgroImport Ltd" />}
    </Field>}
    <Button type="submit" size="lg" className="w-full" disabled={isSubmitting}>
      {isSubmitting && <Loader2 aria-hidden="true" className="size-4 animate-spin" />}
      {isSubmitting ? "Saving profile..." : "Complete buyer profile"}
    </Button>
  </form>;
}
