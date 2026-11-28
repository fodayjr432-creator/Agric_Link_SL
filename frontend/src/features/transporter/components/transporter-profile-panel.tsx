"use client";

import { useState } from "react";
import { Loader2 } from "lucide-react";
import { Alert, AlertDescription, AlertTitle } from "@/components/ui/alert";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { PageHeading } from "@/components/shared/page-heading";
import { transporterApi } from "@/lib/transporter/api";
import type { TransporterProfile } from "@/types/auth";

export function TransporterProfilePanel({ profile, accountActive }: { profile: TransporterProfile; accountActive: boolean }) {
  const [availability, setAvailability] = useState(profile.availability_status);
  const [saving, setSaving] = useState(false);
  const [message, setMessage] = useState<string | null>(null);
  const [error, setError] = useState<string | null>(null);
  async function setStatus(next: "available" | "unavailable") {
    setSaving(true); setError(null); setMessage(null);
    try {
      const updated = await transporterApi.updateAvailability(next);
      setAvailability(updated.availability_status);
      setMessage(`Availability updated to ${updated.availability_status}.`);
    } catch (cause) { setError(cause instanceof Error ? cause.message : "Unable to update availability."); }
    finally { setSaving(false); }
  }
  return <>
    <PageHeading title="Transporter profile" description="Your account details and transport information currently stored by AgriLink." />
    {message && <Alert className="mb-4"><AlertTitle>Profile updated</AlertTitle><AlertDescription>{message}</AlertDescription></Alert>}
    {error && <Alert variant="destructive" className="mb-4"><AlertTitle>Availability not updated</AlertTitle><AlertDescription>{error}</AlertDescription></Alert>}
    <div className="grid gap-6 lg:grid-cols-2">
      <Card className="bg-white"><CardHeader><CardTitle>Transport details</CardTitle></CardHeader><CardContent><dl className="grid gap-5 sm:grid-cols-2"><Info label="Vehicle type" value={profile.vehicle_type}/><Info label="Vehicle capacity" value={`${Number(profile.vehicle_capacity_kg).toLocaleString()} kg`}/><Info label="Operating locations" value={profile.operating_locations}/><Info label="Account username" value={profile.username}/><Info label="Account status" value={accountActive ? "Active" : "Inactive"}/></dl></CardContent></Card>
      <Card className="bg-white"><CardHeader><CardTitle>Availability</CardTitle></CardHeader><CardContent><p className="text-sm text-muted-foreground">Your current status is <strong className="capitalize text-foreground">{availability}</strong>.</p><div className="mt-4 flex flex-wrap gap-2"><Button variant={availability === "available" ? "default" : "outline"} disabled={saving || availability === "available" || availability === "busy"} onClick={() => void setStatus("available")}>{saving && availability !== "available" ? <Loader2 className="size-4 animate-spin"/> : null}Set available</Button><Button variant="outline" disabled={saving || availability === "unavailable" || availability === "busy"} onClick={() => void setStatus("unavailable")}>Set unavailable</Button></div>{availability === "busy" && <p className="mt-3 text-xs leading-5 text-muted-foreground">Availability is managed by delivery assignment and completion while you have active work.</p>}</CardContent></Card>
    </div>
    <Alert className="mt-6"><AlertTitle>Profile editing is limited</AlertTitle><AlertDescription>The backend accepts vehicle profile updates, but its update service resets availability to “available”. To avoid changing assignment eligibility unexpectedly, this portal currently displays transport details without editing them. Company details and verification documents are not supported by the current API.</AlertDescription></Alert>
  </>;
}

function Info({ label, value }: { label: string; value: string }) { return <div><dt className="text-xs font-medium uppercase tracking-wide text-muted-foreground">{label}</dt><dd className="mt-1 break-words text-sm font-medium">{value || "Not provided"}</dd></div>; }
