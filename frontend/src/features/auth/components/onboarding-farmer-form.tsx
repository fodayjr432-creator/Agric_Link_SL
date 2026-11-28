"use client";
import { useState } from "react";
import { useRouter } from "next/navigation";
import { useForm } from "react-hook-form";
import { zodResolver } from "@hookform/resolvers/zod";
import { Loader2 } from "lucide-react";
import { Alert, AlertDescription, AlertTitle } from "@/components/ui/alert";
import { Button } from "@/components/ui/button";
import { Field } from "@/components/shared/field";
import { Input } from "@/components/ui/input";
import { browserApiRequest } from "@/lib/api/browser";
import { ApiError, fieldErrorsFromPayload } from "@/lib/api/errors";
import { dashboardPath, loginPath } from "@/lib/auth/routing";
import { farmerProfileSchema, type FarmerProfileForm } from "@/lib/auth/validation";
import type { FarmerProfile } from "@/types/auth";

export function OnboardingFarmerForm({ initialProfile }: { initialProfile: FarmerProfile | null }) {
  const router = useRouter();
  const [rootError, setRootError] = useState<string | null>(null);
  const form = useForm<FarmerProfileForm>({
    resolver: zodResolver(farmerProfileSchema),
    defaultValues: {
      farm_location: initialProfile?.farm_location ?? "",
      farm_size_hectares: initialProfile?.farm_size_hectares != null ? String(initialProfile.farm_size_hectares) : "",
      community: initialProfile?.community ?? "",
    },
  });
  const isSubmitting = form.formState.isSubmitting;

  async function onSubmit(values: FarmerProfileForm) {
    if (isSubmitting) return;
    setRootError(null);
    try {
      await browserApiRequest<FarmerProfile>("/farmers/profile", {
        method: "POST",
        body: JSON.stringify({
          farm_location: values.farm_location,
          farm_size_hectares: values.farm_size_hectares ? Number(values.farm_size_hectares) : null,
          community: values.community ?? "",
        }),
      });
      router.replace(dashboardPath("farmer"));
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
          form.setError(name as keyof FarmerProfileForm, { message });
        }
        setRootError(Object.keys(fields).length ? "Please correct the highlighted fields." : error.message);
      } else {
        setRootError("The request could not be completed.");
      }
    }
  }

  return <form onSubmit={form.handleSubmit(onSubmit)} className="space-y-5" noValidate>
    {rootError && <Alert variant="destructive"><AlertTitle>Unable to save farmer profile</AlertTitle><AlertDescription>{rootError}</AlertDescription></Alert>}
    <Field id="farm_location" label="Farm location" error={form.formState.errors.farm_location?.message}>
      {({ id, describedBy, invalid }) => <Input {...form.register("farm_location")} id={id} aria-describedby={describedBy} aria-invalid={invalid} placeholder="Village, town or collection area" />}
    </Field>
    <Field id="farm_size_hectares" label="Farm size (hectares)" description="Optional. Leave blank if not yet known." error={form.formState.errors.farm_size_hectares?.message}>
      {({ id, describedBy, invalid }) => <Input {...form.register("farm_size_hectares")} id={id} type="number" min="0" step="0.01" aria-describedby={describedBy} aria-invalid={invalid} placeholder="e.g. 2.5" />}
    </Field>
    <Field id="community" label="Community" description="Optional." error={form.formState.errors.community?.message}>
      {({ id, describedBy, invalid }) => <Input {...form.register("community")} id={id} aria-describedby={describedBy} aria-invalid={invalid} placeholder="e.g. Kailahun" />}
    </Field>
    <Button type="submit" size="lg" className="w-full" disabled={isSubmitting}>
      {isSubmitting && <Loader2 aria-hidden="true" className="size-4 animate-spin" />}
      {isSubmitting ? "Saving profile..." : "Complete farmer profile"}
    </Button>
  </form>;
}