"use client";
import { useEffect } from "react";
import { authClient } from "@/lib/auth/client";

export function SessionCleanup({ active }: { active: boolean }) {
  useEffect(() => {
    if (!active) return;
    void authClient.sessionOrNull().catch(() => undefined);
  }, [active]);
  return null;
}