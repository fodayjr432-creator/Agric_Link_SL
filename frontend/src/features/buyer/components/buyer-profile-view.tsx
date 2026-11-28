"use client";
import { useCallback, useEffect, useState } from "react";
import { useForm, useWatch } from "react-hook-form";
import { zodResolver } from "@hookform/resolvers/zod";
import { Loader2 } from "lucide-react";
import { Alert, AlertDescription, AlertTitle } from "@/components/ui/alert";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card";
import { Field } from "@/components/shared/field";
import { Input } from "@/components/ui/input";
import { buyerApi } from "@/lib/buyer/api";
import type { BuyerProfile } from "@/lib/buyer/types";
import { ApiError, fieldErrorsFromPayload } from "@/lib/api/errors";
import { authClient } from "@/lib/auth/client";
import { buyerProfileSchema, type BuyerProfileForm } from "@/lib/auth/validation";
import type { AuthenticatedUser } from "@/types/auth";

export function BuyerProfileView({ user }: { user: AuthenticatedUser }) {
  const [profile, setProfile] = useState<BuyerProfile | null>(null);
  const [loading, setLoading] = useState(true);
  const [editing, setEditing] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const form = useForm<BuyerProfileForm>({ resolver: zodResolver(buyerProfileSchema), defaultValues: { buyer_type: "individual", business_name: "" } });
  const buyerType = useWatch({ control: form.control, name: "buyer_type" });
  const load = useCallback(async () => {
    setError(null);
    try {
      const result = await buyerApi.profile();
      setProfile(result);
      form.reset({ buyer_type: result.buyer_type, business_name: result.business_name ?? "" });
    } catch (cause) { setError(cause instanceof Error ? cause.message : "Unable to load your buyer profile."); }
    finally { setLoading(false); }
  }, [form]);
  useEffect(() => { const timer = window.setTimeout(() => void load(), 0); return () => window.clearTimeout(timer); }, [load]);
  async function save(values: BuyerProfileForm) {
    setError(null);
    try {
      const result = await buyerApi.updateProfile({ buyer_type: values.buyer_type, ...(values.buyer_type === "business" ? { business_name: values.business_name } : {}) });
      setProfile(result); form.reset({ buyer_type: result.buyer_type, business_name: result.business_name }); setEditing(false);
    } catch (cause) {
      if (cause instanceof ApiError && cause.status === 401) { await authClient.logout().catch(() => undefined); window.location.replace("/login?reason=expired"); return; }
      if (cause instanceof ApiError) {
        const fields = fieldErrorsFromPayload(cause.payload);
        for (const [key, message] of Object.entries(fields)) form.setError(key as keyof BuyerProfileForm, { message });
        setError(Object.keys(fields).length ? "Please correct the highlighted fields." : cause.message);
      } else setError(cause instanceof Error ? cause.message : "Unable to save your profile.");
    }
  }
  if (loading) return <p className="flex items-center gap-2 text-sm text-muted-foreground"><Loader2 className="size-4 animate-spin" />Loading buyer profile…</p>;
  if (!profile) return <Alert variant="destructive"><AlertTitle>Buyer profile unavailable</AlertTitle><AlertDescription>{error ?? "No buyer profile was returned by the service."}</AlertDescription></Alert>;
  return <Card className="max-w-3xl"><CardHeader className="flex-row items-start justify-between gap-4"><div><CardTitle>Buyer account</CardTitle><CardDescription className="mt-1">Manage the buyer details supported by your account.</CardDescription></div><Button variant="outline" size="sm" onClick={() => { setEditing((old) => !old); form.reset({ buyer_type: profile.buyer_type, business_name: profile.business_name }); setError(null); }}>{editing ? "Cancel" : "Edit profile"}</Button></CardHeader><CardContent>
    {error && <Alert variant="destructive" className="mb-5"><AlertTitle>Profile update</AlertTitle><AlertDescription>{error}</AlertDescription></Alert>}
    <div className="mb-6 grid gap-4 sm:grid-cols-2">
      {[ ["Name", user.full_name || user.username], ["Username", user.username], ["Email", user.email], ["Phone", user.phone], ["District", user.district] ].map(([label, value]) => <div key={label}><p className="text-xs font-semibold uppercase tracking-wide text-muted-foreground">{label}</p><p className="mt-1 text-sm">{value || "Not provided"}</p></div>)}
    </div>
    {editing ? <form className="space-y-4" noValidate onSubmit={form.handleSubmit(save)}>
      <Field id="buyer_type" label="Buyer type" error={form.formState.errors.buyer_type?.message}>{({ id, describedBy, invalid }) => <select {...form.register("buyer_type")} id={id} aria-describedby={describedBy} aria-invalid={invalid} className="h-10 w-full rounded-lg border bg-white px-3 text-sm"><option value="individual">Individual</option><option value="business">Business</option></select>}</Field>
      {buyerType === "business" && <Field id="business_name" label="Business name" error={form.formState.errors.business_name?.message}>{({ id, describedBy, invalid }) => <Input {...form.register("business_name")} id={id} aria-describedby={describedBy} aria-invalid={invalid} />}</Field>}
      <div className="flex justify-end"><Button type="submit" disabled={form.formState.isSubmitting}>{form.formState.isSubmitting && <Loader2 className="size-4 animate-spin" />}Save profile</Button></div>
    </form> : <div className="grid gap-4 sm:grid-cols-2"><div><p className="text-xs font-semibold uppercase tracking-wide text-muted-foreground">Buyer type</p><p className="mt-1 text-sm capitalize">{profile.buyer_type}</p></div>{profile.buyer_type === "business" && <div><p className="text-xs font-semibold uppercase tracking-wide text-muted-foreground">Business name</p><p className="mt-1 text-sm">{profile.business_name}</p></div>}</div>}
    <p className="mt-6 rounded-lg bg-secondary p-3 text-xs leading-5 text-secondary-foreground">Your current buyer profile contract only supports buyer type and business name. Name, contact and district details are shown from your account and cannot be edited here.</p>
  </CardContent></Card>;
}
