import Link from "next/link";
import { Button } from "@/components/ui/button";
export default function NotFound() {
  return <main className="mx-auto flex min-h-screen max-w-xl flex-col items-center justify-center px-6 text-center">
    <p className="text-sm font-semibold uppercase tracking-[0.16em] text-primary">404</p>
    <h1 className="mt-3 text-3xl font-semibold tracking-tight">Page not found</h1>
    <p className="mt-3 text-muted-foreground">This page may have moved or is not available yet.</p>
    <Button asChild className="mt-6"><Link href="/">Return home</Link></Button>
  </main>;
}
