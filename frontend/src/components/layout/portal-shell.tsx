"use client";
import Link from "next/link";
import { usePathname } from "next/navigation";
import {
  Bell, ChartNoAxesCombined, ClipboardList, LayoutDashboard, Menu, Package,
  ShoppingBasket, Sprout, Truck, Users, Wallet, ScrollText, type LucideIcon,
} from "lucide-react";
import { cn } from "@/lib/utils";

export type NavigationIcon = "dashboard" | "basket" | "orders" | "truck" | "users" | "package" | "wallet" | "chart" | "bell" | "activity";
export type NavigationItem = { label: string; href?: string; icon: NavigationIcon; disabled?: boolean };
const icons: Record<NavigationIcon, LucideIcon> = {
  dashboard: LayoutDashboard, basket: ShoppingBasket, orders: ClipboardList, truck: Truck,
  users: Users, package: Package, wallet: Wallet, chart: ChartNoAxesCombined, bell: Bell, activity: ScrollText,
};
function NavigationLinks({ navigation, pathname }: { navigation: NavigationItem[]; pathname: string }) {
  return <ul className="space-y-1">{navigation.map((item) => {
    const Icon = icons[item.icon];
    const active = item.href
      ? item.label === "Overview"
        ? pathname === item.href
        : pathname === item.href || pathname.startsWith(item.href + "/")
      : false;
    return <li key={item.label}>{item.disabled || !item.href
      ? <span aria-disabled="true" className="flex cursor-not-allowed items-center gap-3 rounded-lg px-3 py-2.5 text-sm text-muted-foreground/70"><Icon aria-hidden="true" className="size-4" />{item.label}</span>
      : <Link aria-current={active ? "page" : undefined} className={cn("flex items-center gap-3 rounded-lg px-3 py-2.5 text-sm font-medium transition-colors", active ? "bg-sidebar-accent text-sidebar-accent-foreground" : "text-muted-foreground hover:bg-muted hover:text-foreground")} href={item.href}><Icon aria-hidden="true" className="size-4" />{item.label}</Link>}
    </li>;
  })}</ul>;
}
export function PortalShell({ children, title, navigation, headerActions }: { children: React.ReactNode; title: string; navigation: NavigationItem[]; headerActions?: React.ReactNode }) {
  const pathname = usePathname();
  return <div className="min-h-screen lg:grid lg:grid-cols-[256px_minmax(0,1fr)]">
    <aside className="hidden border-r border-sidebar-border bg-sidebar lg:flex lg:flex-col">
      <Brand />
      <nav aria-label="Primary navigation" className="flex-1 px-4 py-5"><NavigationLinks navigation={navigation} pathname={pathname} /></nav>
      <div className="border-t border-sidebar-border px-5 py-4 text-xs text-muted-foreground">AgriLink SL</div>
    </aside>
    <div className="min-w-0">
      <header className="sticky top-0 z-20 flex min-h-16 items-center justify-between border-b bg-white/95 px-4 backdrop-blur sm:px-6 lg:px-8">
        <div className="flex items-center gap-3">
          <details className="relative lg:hidden">
            <summary aria-label="Open navigation menu" className="flex size-10 cursor-pointer list-none items-center justify-center rounded-lg border bg-white text-foreground hover:bg-muted [&::-webkit-details-marker]:hidden"><Menu aria-hidden="true" className="size-5" /></summary>
            <nav aria-label="Mobile navigation" className="absolute left-0 top-12 z-30 w-64 rounded-xl border bg-white p-3 shadow-lg"><Brand compact /><NavigationLinks navigation={navigation} pathname={pathname} /></nav>
          </details>
          <div className="lg:hidden"><Brand compact /></div>
          <div className="hidden text-sm text-muted-foreground sm:block"><span className="text-foreground">{title}</span></div>
        </div>
        <div className="flex items-center gap-2 text-sm font-medium text-primary">{headerActions}<span className="hidden sm:inline">Sierra Leone</span><Sprout aria-hidden="true" className="size-5" /></div>
      </header>
      <main id="main-content" className="mx-auto w-full max-w-[1440px] p-4 sm:p-6 lg:p-8">{children}</main>
    </div>
  </div>;
}
function Brand({ compact = false }: { compact?: boolean }) {
  return <Link className={cn("flex items-center gap-3 px-5 py-5", compact && "mb-2 border-b")} href="/">
    <span className="flex size-10 items-center justify-center rounded-xl bg-primary text-primary-foreground"><Sprout aria-hidden="true" className="size-6" /></span>
    <span className="flex flex-col"><span className="text-base font-bold tracking-tight text-foreground">AgriLink <span className="text-primary">SL</span></span>{!compact && <span className="text-xs text-muted-foreground">Farm to market, connected</span>}</span>
  </Link>;
}
