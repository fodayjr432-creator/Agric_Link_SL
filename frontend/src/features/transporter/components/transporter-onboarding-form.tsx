"use client";

import { useState } from "react";
import { useRouter } from "next/navigation";
import { z } from "zod";
import { Alert, AlertDescription, AlertTitle } from "@/components/ui/alert";
import { Button } from "@/components/ui/button";
import { Field } from "@/components/shared/field";
import { Input } from "@/components/ui/input";
import { transporterApi } from "@/lib/transporter/api";
import type { TransporterProfile } from "@/types/auth";

const schema = z.object({
  vehicle_type: z.string().trim().min(1, "Vehicle type is required.").max(100, "Vehicle type is too long."),
  vehicle_capacity_kg: z.string().trim().refine((value) => Number.isFinite(Number(value)) && Number(value) > 0, "Capacity must be greater than zero.").refine((value) => /^\d+(\.\d{1,2})?$/.test(value), "Use up to two decimal places."),
  operating_locations: z.string().trim().min(1, "Operating locations are required.").max(255, "Operating locations are too long."),
});
type FormErrors = Partial<Record<keyof z.infer<typeof schema>, string>>;

export function TransporterOnboardingForm({ profile }: { profile: TransporterProfile | null }) {
  const router = useRouter();
  const [values, setValues] = useState({
    vehicle_type: profile?.vehicle_type ?? "",
    vehicle_capacity_kg: profile ? String(profile.vehicle_capacity_kg) : "",
    operating_locations: profile?.operating_locations ?? "",
  });
  const [errors, setErrors] = useState<FormErrors>({});
  const [submitError, setSubmitError] = useState<string | null>(null);
  const [saving, setSaving] = useState(false);

  async function submit(event: React.FormEvent<HTMLFormElement>) {
    event.preventDefault();
    const parsed = schema.safeParse(values);
    if (!parsed.success) {
      const next: FormErrors = {};
      for (const issue of parsed.error.issues) {
        const key = issue.path[0] as keyof FormErrors;
        if (key && !next[key]) next[key] = issue.message;
      }
      setErrors(next);
      return;
    }
    setErrors({});
    setSubmitError(null);
    setSaving(true);
    try {
      await transporterApi.createProfile({ ...parsed.data, vehicle_capacity_kg: Number(parsed.data.vehicle_capacity_kg) });
      router.replace("/dashboard/transporter");
      router.refresh();
    } catch (error) {
      setSubmitError(error instanceof Error ? error.message : "Unable to save your transporter profile.");
    } finally {
      setSaving(false);
    }
  }

  return <form onSubmit={submit} className="space-y-5" noValidate>
    {submitError && <Alert variant="destructive"><AlertTitle>Profile not saved</AlertTitle><AlertDescription>{submitError}</AlertDescription></Alert>}
    <div className="rounded-xl border border-border bg-white p-5">
      <h2 className="font-semibold">Transport details</h2>
      <p className="mt-1 text-sm text-muted-foreground">These are the transporter details supported by the current service.</p>
      <div className="mt-5 grid gap-5 sm:grid-cols-2">
        <Field id="vehicle_type" label="Vehicle type" error={errors.vehicle_type}>
          {({ id, describedBy, invalid }) => <Input id={id} aria-describedby={describedBy} aria-invalid={invalid} value={values.vehicle_type} onChange={(event) => setValues({ ...values, vehicle_type: event.target.value })} placeholder="e.g. Pickup truck" />}
        </Field>
        <Field id="vehicle_capacity_kg" label="Vehicle capacity (kg)" error={errors.vehicle_capacity_kg}>
          {({ id, describedBy, invalid }) => <Input id={id} type="number" min="0.01" step="0.01" inputMode="decimal" aria-describedby={describedBy} aria-invalid={invalid} value={values.vehicle_capacity_kg} onChange={(event) => setValues({ ...values, vehicle_capacity_kg: event.target.value })} placeholder="e.g. 1200" />}
        </Field>
        <div className="sm:col-span-2">
          <Field id="operating_locations" label="Operating locations" description="Enter the districts or areas you serve." error={errors.operating_locations}>
            {({ id, describedBy, invalid }) => <Input id={id} aria-describedby={describedBy} aria-invalid={invalid} value={values.operating_locations} onChange={(event) => setValues({ ...values, operating_locations: event.target.value })} placeholder="e.g. Bo, Kenema" />}
          </Field>
        </div>
      </div>
    </div>
    <p className="text-sm leading-6 text-muted-foreground">Personal information comes from your account. Company registration, identity documents and vehicle documents are not collected by the current backend.</p>
    <Button type="submit" disabled={saving}>{saving ? "Saving profile…" : "Save transporter profile"}</Button>
  </form>;
}
