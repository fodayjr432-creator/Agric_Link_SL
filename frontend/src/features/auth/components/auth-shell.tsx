import Link from "next/link";
import type { ReactNode } from "react";
import { ShieldCheck, Sprout, Truck, ShoppingBasket } from "lucide-react";
import { Card, CardContent } from "@/components/ui/card";

export function AuthShell({ title, description, children, footer }: {
  title: string;
  description: string;
  children: ReactNode;
  footer?: ReactNode;
}) {
  return <div className="min-h-screen bg-background lg:grid lg:grid-cols-[minmax(0,1fr)_minmax(0,1fr)]">
    <section className="relative hidden overflow-hidden bg-primary px-10 py-12 text-primary-foreground lg:flex lg:flex-col lg:justify-between">
      <div className="absolute -right-24 -top-24 size-80 rounded-full bg-white/10" aria-hidden="true" />
      <div className="absolute -bottom-32 -left-24 size-96 rounded-full bg-white/5" aria-hidden="true" />
      <Link href="/" className="relative flex items-center gap-3">
        <span className="flex size-11 items-center justify-center rounded-xl bg-white/15"><Sprout aria-hidden="true" className="size-6" /></span>
        <span className="flex flex-col"><span className="text-lg font-bold tracking-tight">AgriLink <span className="text-secondary">SL</span></span><span className="text-sm text-primary-foreground/70">Farm to market, connected</span></span>
      </Link>
      <div className="relative max-w-md">
        <p className="text-sm font-semibold uppercase tracking-[0.18em] text-primary-foreground/70">Sierra Leone agricultural marketplace</p>
        <h2 className="mt-4 text-4xl font-semibold leading-tight">Connecting the people who grow, buy and move produce.</h2>
        <p className="mt-5 text-base leading-7 text-primary-foreground/80">A secure, role-based workspace for farmers, buyers and transporters.</p>
        <ul className="mt-8 space-y-4 text-sm text-primary-foreground/90">
          <li className="flex items-center gap-3"><ShieldCheck aria-hidden="true" className="size-5 text-secondary" />Secure session handling</li>
          <li className="flex items-center gap-3"><ShoppingBasket aria-hidden="true" className="size-5 text-secondary" />Marketplace and order workflows</li>
          <li className="flex items-center gap-3"><Truck aria-hidden="true" className="size-5 text-secondary" />Delivery coordination</li>
        </ul>
      </div>
      <p className="relative text-xs text-primary-foreground/60">Payments and escrow are simulated in this phase.</p>
    </section>
    <main className="flex min-h-screen items-center justify-center px-4 py-10 sm:px-8">
      <div className="w-full max-w-md">
        <div className="mb-7 lg:hidden"><Link href="/" className="inline-flex items-center gap-2 text-base font-bold tracking-tight text-foreground"><span className="flex size-9 items-center justify-center rounded-lg bg-primary text-primary-foreground"><Sprout aria-hidden="true" className="size-5" /></span>AgriLink <span className="text-primary">SL</span></Link></div>
        <Card className="border-border/80 shadow-sm">
          <CardContent className="p-6 sm:p-8">
            <h1 className="text-2xl font-semibold tracking-tight">{title}</h1>
            <p className="mt-2 text-sm leading-6 text-muted-foreground">{description}</p>
            <div className="mt-7">{children}</div>
            {footer && <div className="mt-6 border-t pt-5 text-sm text-muted-foreground">{footer}</div>}
          </CardContent>
        </Card>
      </div>
    </main>
  </div>;
}