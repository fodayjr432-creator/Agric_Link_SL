"use client";

import { useCallback, useEffect, useState } from "react";
import { useForm } from "react-hook-form";
import { zodResolver } from "@hookform/resolvers/zod";
import { Loader2 } from "lucide-react";
import { Alert, AlertDescription, AlertTitle } from "@/components/ui/alert";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card";
import { Field } from "@/components/shared/field";
import { Input } from "@/components/ui/input";
import { PageHeading } from "@/components/shared/page-heading";
import { ApiError, fieldErrorsFromPayload } from "@/lib/api/errors";
import { buyerApi } from "@/lib/buyer/api";
import { authClient } from "@/lib/auth/client";
import { businessProfileSchema, type BusinessProfileForm } from "@/lib/auth/validation";
import type { AuthenticatedUser, BuyerProfile } from "@/types/auth";

export function BusinessBuyerProfile({ user, initialProfile }: { user: AuthenticatedUser; initialProfile: BuyerProfile }) {
  const [profile, setProfile] = useState(initialProfile);
  const [loading, setLoading] = useState(true);
  const [editing, setEditing] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [notice, setNotice] = useState<string | null>(null);
  const form = useForm<BusinessProfileForm>({ resolver: zodResolver(businessProfileSchema), defaultValues: { business_name: initialProfile.business_name } });
  const load = useCallback(async () => {
    try {
      const result = await buyerApi.profile();
      if (result.buyer_type !== "business") throw new Error("This account is no longer set up as a business buyer.");
      setProfile(result); form.reset({ business_name: result.business_name }); setError(null);
    } catch (cause) { setError(cause instanceof Error ? cause.message : "Unable to load the business profile."); }
    finally { setLoading(false); }
  }, [form]);
  useEffect(() => { const timer = window.setTimeout(() => void load(), 0); return () => window.clearTimeout(timer); }, [load]);
  async function save(values: BusinessProfileForm) {
    setError(null); setNotice(null);
    try {
      const updated = await buyerApi.updateProfile({ buyer_type: "business", business_name: values.business_name.trim() });
      setProfile(updated); form.reset({ business_name: updated.business_name }); setEditing(false); setNotice("Business name saved.");
    } catch (cause) {
      if (cause instanceof ApiError && cause.status === 401) { await authClient.logout().catch(() => undefined); window.location.replace("/login?reason=expired"); return; }
      if (cause instanceof ApiError) {
        const fields = fieldErrorsFromPayload(cause.payload);
        for (const [key, message] of Object.entries(fields)) form.setError(key as keyof BusinessProfileForm, { message });
        setError(Object.keys(fields).length ? "Please correct the highlighted field." : cause.message);
      } else setError(cause instanceof Error ? cause.message : "Unable to save your business profile.");
    }
  }
  return <>
    <PageHeading title="Business profile" description="Manage the business identity supported by your buyer account."/>
    {loading ? <p className="flex items-center gap-2 text-sm text-muted-foreground"><Loader2 className="size-4 animate-spin"/>Loading business profile…</p> : <Card className="max-w-3xl bg-white"><CardHeader className="flex-row items-start justify-between gap-4"><div><CardTitle>{profile.business_name}</CardTitle><CardDescription className="mt-1">Business buyer account</CardDescription></div><Button variant="outline" size="sm" onClick={() => { setEditing((current) => !current); form.reset({ business_name: profile.business_name }); setError(null); }}>{editing ? "Cancel" : "Edit business name"}</Button></CardHeader><CardContent>
      {error && <Alert variant="destructive" className="mb-4"><AlertTitle>Profile not updated</AlertTitle><AlertDescription>{error}</AlertDescription></Alert>}
      {notice && <Alert className="mb-4"><AlertTitle>Profile saved</AlertTitle><AlertDescription>{notice}</AlertDescription></Alert>}
      <div className="mb-6 grid gap-4 sm:grid-cols-2">{[["Account contact", user.full_name || user.username], ["Username", user.username], ["Email", user.email], ["Phone", user.phone], ["District", user.district]].map(([label, value]) => <div key={label}><p className="text-xs font-semibold uppercase tracking-wide text-muted-foreground">{label}</p><p className="mt-1 text-sm">{value || "Not provided"}</p></div>)}</div>
      {editing ? <form className="space-y-4" noValidate onSubmit={form.handleSubmit(save)}><Field id="business_name" label="Business name" description="This is the only business-specific field supported by the current buyer profile API." error={form.formState.errors.business_name?.message}>{({ id, describedBy, invalid }) => <Input {...form.register("business_name")} id={id} aria-describedby={describedBy} aria-invalid={invalid}/>}</Field><div className="flex justify-end"><Button type="submit" disabled={form.formState.isSubmitting}>{form.formState.isSubmitting && <Loader2 className="size-4 animate-spin"/>}Save business name</Button></div></form> : <div className="grid gap-4 sm:grid-cols-2"><div><p className="text-xs font-semibold uppercase tracking-wide text-muted-foreground">Buyer type</p><p className="mt-1 text-sm">Business</p></div><div><p className="text-xs font-semibold uppercase tracking-wide text-muted-foreground">Business name</p><p className="mt-1 text-sm">{profile.business_name}</p></div></div>}
      <p className="mt-6 rounded-lg bg-secondary p-3 text-xs leading-5 text-secondary-foreground">Contact information is read from your account. The current API does not support a separate company address, registration number, procurement contacts, or business documents.</p>
    </CardContent></Card>}
  </>;
}
