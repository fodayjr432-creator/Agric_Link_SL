import Link from "next/link";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card";
import { PortalShell, type NavigationItem } from "@/components/layout/portal-shell";
import { PageHeading } from "@/components/shared/page-heading";
const navigation: NavigationItem[] = [
  { label: "Overview", href: "/", icon: "dashboard" }, { label: "Marketplace", icon: "basket", disabled: true },
  { label: "Orders", icon: "orders", disabled: true }, { label: "Deliveries", icon: "truck", disabled: true },
];
const capabilities = [
  { title: "For farmers", description: "Manage produce listings and respond to incoming orders." },
  { title: "For buyers", description: "Discover produce, place orders and follow delivery progress." },
  { title: "For transporters", description: "Manage assigned deliveries and update their progress." },
];
export default function Home() {
  return <PortalShell title="Overview" navigation={navigation} headerActions={<div className="flex items-center gap-2">
    <Button asChild variant="ghost" size="sm"><Link href="/login">Sign in</Link></Button>
    <Button asChild size="sm"><Link href="/register">Create account</Link></Button>
  </div>}>
    <PageHeading title="Farm to market, connected." description="AgriLink SL brings Sierra Leone's farmers, buyers and transporters together through one marketplace." />
    <section aria-label="Marketplace capabilities" className="grid gap-4 md:grid-cols-3">
      {capabilities.map((item) => <Card key={item.title} className="border-white shadow-sm">
        <CardHeader><CardTitle className="text-lg">{item.title}</CardTitle><CardDescription>{item.description}</CardDescription></CardHeader>
        <CardContent className="text-sm text-muted-foreground">Built around verified marketplace, order and delivery workflows.</CardContent>
      </Card>)}
    </section>
    <p className="mt-8 rounded-xl border border-primary/15 bg-secondary p-4 text-sm leading-6 text-secondary-foreground">This shared workspace foundation is ready for role-specific experiences to be added incrementally.</p>
  </PortalShell>;
}
