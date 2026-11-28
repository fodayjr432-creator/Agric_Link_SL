"use client";
import { useState } from "react";
import { Loader2 } from "lucide-react";
import { Button } from "@/components/ui/button";
import { adminApi } from "@/lib/admin/api";
import type { AdminUser } from "@/lib/admin/types";

export function DeactivateUserButton({ user, canDeactivate, onDeactivated }: {
  user: AdminUser;
  canDeactivate: boolean;
  onDeactivated: (userId: string) => void;
}) {
  const [confirming, setConfirming] = useState(false);
  const [pending, setPending] = useState(false);
  const [error, setError] = useState<string | null>(null);

  if (!canDeactivate) return null;

  async function deactivate() {
    if (pending) return;
    setPending(true);
    setError(null);
    try {
      await adminApi.deactivateUser(user.id);
      setConfirming(false);
      onDeactivated(user.id);
    } catch (deactivateError) {
      setError(deactivateError instanceof Error ? deactivateError.message : "Unable to deactivate this account.");
    } finally {
      setPending(false);
    }
  }

  if (!confirming) return <Button variant="outline" size="sm" onClick={() => setConfirming(true)}>Deactivate</Button>;

  return <div className="flex flex-col items-start gap-2">
    <div className="flex gap-2">
      <Button variant="destructive" size="sm" onClick={() => void deactivate()} disabled={pending}>
        {pending && <Loader2 aria-hidden="true" className="size-4 animate-spin" />}Confirm
      </Button>
      <Button variant="ghost" size="sm" onClick={() => setConfirming(false)} disabled={pending}>Cancel</Button>
    </div>
    {error && <p role="alert" className="text-xs font-medium text-destructive">{error}</p>}
  </div>;
}