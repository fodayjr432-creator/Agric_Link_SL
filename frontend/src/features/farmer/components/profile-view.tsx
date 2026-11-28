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
import { browserApiRequest } from "@/lib/api/browser";
import { ApiError, fieldErrorsFromPayload } from "@/lib/api/errors";
import { authClient } from "@/lib/auth/client";
import { farmerProfileSchema, type FarmerProfileForm } from "@/lib/auth/validation";
import type { AuthenticatedUser, FarmerProfile } from "@/types/auth";

interface ProfileViewProps {
  user: AuthenticatedUser | null;
}

export function ProfileView({ user }: ProfileViewProps) {
  const [rootError, setRootError] = useState<string | null>(null);
  const [profile, setProfile] = useState<FarmerProfile | null>(null);
  const [loading, setLoading] = useState(true);
  const [saving, setSaving] = useState(false);
  const [editMode, setEditMode] = useState(false);

  const form = useForm<FarmerProfileForm>({
    resolver: zodResolver(farmerProfileSchema),
    defaultValues: { farm_location: "", farm_size_hectares: "", community: "" },
  });

  const loadProfile = useCallback(async () => {
    setLoading(true);
    setRootError(null);
    try {
      const data = await browserApiRequest<FarmerProfile>("/farmers/profile/me");
      setProfile(data);
      form.reset({
        farm_location: data.farm_location,
        farm_size_hectares: data.farm_size_hectares != null ? String(data.farm_size_hectares) : "",
        community: data.community,
      });
    } catch (error) {
      if (error instanceof ApiError && error.status === 404) {
        setProfile(null);
      } else {
        setRootError(error instanceof Error ? error.message : "Unable to load your farmer profile.");
      }
    } finally {
      setLoading(false);
    }
  }, [form]);

  useEffect(() => {
    const timer = window.setTimeout(() => { void loadProfile(); }, 0);
    return () => window.clearTimeout(timer);
  }, [loadProfile]);

  async function onSubmit(values: FarmerProfileForm) {
    setSaving(true);
    setRootError(null);
    try {
      const data = await browserApiRequest<FarmerProfile>("/farmers/profile/me", {
        method: "PATCH",
        body: JSON.stringify({
          farm_location: values.farm_location,
          farm_size_hectares: values.farm_size_hectares ? Number(values.farm_size_hectares) : null,
          community: values.community ?? "",
        }),
      });
      setProfile(data);
      form.reset({
        farm_location: data.farm_location,
        farm_size_hectares: data.farm_size_hectares != null ? String(data.farm_size_hectares) : "",
        community: data.community,
      });
      setEditMode(false);
    } catch (error) {
      setSaving(false);
      if (error instanceof ApiError && error.status === 401) {
        await authClient.logout().catch(() => undefined);
        window.location.replace("/login?reason=expired");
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
    } finally {
      setSaving(false);
    }
  }

  const complete = Boolean(profile?.farm_location?.trim());

  if (loading) return (
    <div className="space-y-4"><Loader2 aria-hidden="true" className="size-6 animate-spin" /><p className="text-sm text-muted-foreground">Loading your profile…</p></div>
  );
  if (!profile && !rootError) return <p className="text-sm text-muted-foreground">No farmer profile found. Complete onboarding to add your farm details.</p>;
  if (rootError && !profile) return (
    <div className="rounded-xl border border-destructive/20 bg-white p-4 text-center"><Alert variant="destructive"><AlertTitle>Profile unavailable</AlertTitle><AlertDescription>{rootError}</AlertDescription></Alert></div>
  );
  if (!profile) return null;

  return (
    <Card className="max-w-2xl">
      <CardHeader className="flex-row items-center justify-between gap-3">
        <div className="space-y-1">
          <CardTitle>Farm profile</CardTitle>
          <CardDescription className={!complete ? "text-destructive" : undefined}>Your farm details are {complete ? "complete" : "incomplete"}.</CardDescription>
        </div>
        <div className="flex items-center gap-2">
          {editMode ? <Button variant="outline" size="sm" onClick={() => { setEditMode(false); void loadProfile(); }}>Cancel</Button> : null}
          <Button type="button" size="sm" onClick={() => setEditMode((current) => !current)}>
            {editMode ? "Done" : "Edit farm details"}
          </Button>
        </div>
      </CardHeader>
      <CardContent className="space-y-6">
        <div className="grid gap-4 sm:grid-cols-2">
          <div className="space-y-2"><p className="text-xs font-semibold text-muted-foreground uppercase tracking-wider">Account name</p><p className="text-sm">{user?.full_name || user?.username}</p></div>
          <div className="space-y-2"><p className="text-xs font-semibold text-muted-foreground uppercase tracking-wider">Username</p><p className="font-mono text-xs text-muted-foreground">{user?.username}</p></div>
          <div className="space-y-2"><p className="text-xs font-semibold text-muted-foreground uppercase tracking-wider">Email</p><p className="text-sm">{user?.email}</p></div>
          <div className="space-y-2"><p className="text-xs font-semibold text-muted-foreground uppercase tracking-wider">Phone</p><p className="text-sm">{user?.phone}</p></div>
          <div className="space-y-2"><p className="text-xs font-semibold text-muted-foreground uppercase tracking-wider">District</p><p className="text-sm">{user?.district}</p></div>
          <div className="space-y-2"><p className="text-xs font-semibold text-muted-foreground uppercase tracking-wider">Role</p><p className="text-sm font-medium text-primary">{user?.role}</p></div>
        </div>
        {editMode ? (
          <form onSubmit={form.handleSubmit(onSubmit)} className="space-y-5" noValidate>
            {rootError && <Alert variant="destructive"><AlertTitle>Unable to save profile</AlertTitle><AlertDescription>{rootError}</AlertDescription></Alert>}
            <Field id="farm_location" label="Farm location" error={form.formState.errors.farm_location?.message}>
              {({ id, describedBy, invalid }) => <Input {...form.register("farm_location")} id={id} aria-describedby={describedBy} aria-invalid={invalid} placeholder="Village, town or collection area" />}
            </Field>
            <Field id="farm_size_hectares" label="Farm size (hectares)" description="Optional. Leave blank if not yet known." error={form.formState.errors.farm_size_hectares?.message}>
              {({ id, describedBy, invalid }) => <Input {...form.register("farm_size_hectares")} id={id} type="number" min="0" step="0.01" aria-describedby={describedBy} aria-invalid={invalid} placeholder="e.g. 2.5" />}
            </Field>
            <Field id="community" label="Community" description="Optional." error={form.formState.errors.community?.message}>
              {({ id, describedBy, invalid }) => <Input {...form.register("community")} id={id} aria-describedby={describedBy} aria-invalid={invalid} placeholder="e.g. Kailahun" />}
            </Field>
            <div className="flex justify-end gap-2">
              <Button type="button" variant="outline" onClick={() => { setEditMode(false); void loadProfile(); }}>Cancel</Button>
              <Button type="submit" disabled={saving || form.formState.isSubmitting}>
                {saving || form.formState.isSubmitting ? <Loader2 aria-hidden="true" className="size-4 animate-spin" /> : null}
                {saving || form.formState.isSubmitting ? "Saving…" : "Save farm details"}
              </Button>
            </div>
          </form>
        ) : (
          <div className="space-y-4">
            <div className="space-y-2"><p className="text-xs font-semibold text-muted-foreground uppercase tracking-wider">Farm location</p><p className="text-sm">{profile.farm_location || "Not provided"}</p></div>
            <div className="space-y-2"><p className="text-xs font-semibold text-muted-foreground uppercase tracking-wider">Farm size</p><p className="text-sm">{profile.farm_size_hectares != null ? `${profile.farm_size_hectares} hectares` : "Not provided"}</p></div>
            <div className="space-y-2"><p className="text-xs font-semibold text-muted-foreground uppercase tracking-wider">Community</p><p className="text-sm">{profile.community || "Not provided"}</p></div>
            <div className="space-y-2"><p className="text-xs font-semibold text-muted-foreground uppercase tracking-wider">Profile created</p><p className="text-sm text-muted-foreground">{profile.created_at ? new Date(profile.created_at).toLocaleDateString(undefined, { year: "numeric", month: "short", day: "numeric" }) : "—"}</p></div>
            <p className="text-sm text-secondary">{complete ? "Your profile is complete and visible to buyers." : "Complete your farm location so buyers can find you."}</p>
          </div>
        )}
      </CardContent>
    </Card>
  );
}
