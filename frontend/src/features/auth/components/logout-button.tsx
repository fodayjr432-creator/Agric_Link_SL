"use client";
import { useState } from "react";
import { useRouter } from "next/navigation";
import { Loader2, LogOut } from "lucide-react";
import { Button } from "@/components/ui/button";
import { authClient } from "@/lib/auth/client";
import { loginPath } from "@/lib/auth/routing";

export function LogoutButton() {
  const router = useRouter();
  const [pending, setPending] = useState(false);
  const [error, setError] = useState<string | null>(null);

  async function signOut() {
    if (pending) return;
    setPending(true);
    setError(null);
    try {
      await authClient.logout();
      router.replace(loginPath("loggedOut"));
      router.refresh();
    } catch {
      setError("Could not sign out. Please try again.");
      setPending(false);
    }
  }

  return <div className="flex items-center gap-2">
    {error && <span role="alert" className="hidden text-xs text-destructive sm:inline">{error}</span>}
    <Button type="button" variant="outline" size="sm" onClick={signOut} disabled={pending}>
      {pending ? <Loader2 aria-hidden="true" className="size-4 animate-spin" /> : <LogOut aria-hidden="true" className="size-4" />}
      <span className="hidden sm:inline">{pending ? "Signing out..." : "Sign out"}</span>
    </Button>
  </div>;
}