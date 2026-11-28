"use client";
import { useEffect } from "react";
import { ErrorState } from "@/components/shared/error-state";
export default function ErrorPage({ reset }: { error: Error & { digest?: string }; reset: () => void }) {
  useEffect(() => { /* Keep server error details out of the page and browser logs. */ }, []);
  return <main className="mx-auto flex min-h-screen max-w-2xl items-center p-6"><ErrorState title="We could not load this page" description="Please try again. If the problem continues, come back later." onRetry={reset} /></main>;
}
