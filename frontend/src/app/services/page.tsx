import Link from "next/link";
import { ArrowRight, Boxes, ChartNoAxesColumn, Search, Truck, Users } from "lucide-react";
import { PageIntro, PublicSite, SectionHeading } from "@/features/public/components/public-site";

export const metadata = { title: "Services", description: "Explore current AgriLink SL public features and platform capabilities." };

const publicServices = [
  { icon: Search, title: "Public marketplace discovery", body: "Browse produce listings returned by the Django marketplace API, including their price, quantity, location and availability fields." },
  { icon: Users, title: "Farmer and buyer accounts", body: "Register through the existing account flow and complete supported farmer or buyer profile onboarding. Business buyer registration is handled as a buyer account type." },
];

const backendCapabilities = [
  { icon: Boxes, title: "Listing management", body: "Authenticated API operations for creating, updating and deactivating farmer listings exist. A complete farmer self-service listing portal is not part of this public website." },
  { icon: ChartNoAxesColumn, title: "Market price information", body: "The backend defines public market-price read endpoints. A live market-price interface is not currently included on the public website." },
  { icon: Truck, title: "Orders and delivery coordination", body: "Order and delivery APIs are present, but the public website does not provide complete checkout or transporter workflows. Transporter onboarding remains deferred." },
];

export default function ServicesPage() {
  return <PublicSite>
    <section className="bg-background px-5 py-16 md:px-8 md:py-24"><PageIntro eyebrow="Platform services" title="Useful tools for agricultural discovery" description="AgriLink SL brings marketplace information and account access together. This page separates functions available in the public experience from backend capabilities whose full user workflows are not yet offered here."/></section>
    <section className="mx-auto max-w-7xl px-5 py-14 md:px-8 md:py-20"><SectionHeading eyebrow="Available in the public experience" title="Start with accounts and discovery" body="These are the public-facing capabilities you can use from the AgriLink website today."/><div className="mt-9 grid gap-5 md:grid-cols-2">{publicServices.map(({icon:Icon,title,body})=><article key={title} className="flex gap-4 rounded-2xl border border-border bg-white p-6"><span className="grid size-12 shrink-0 place-items-center rounded-xl bg-primary-soft text-primary"><Icon size={23} aria-hidden="true"/></span><div><h3 className="font-bold text-foreground">{title}</h3><p className="mt-2 text-sm leading-6 text-secondary">{body}</p></div></article>)}</div><div className="mt-8 flex flex-wrap gap-3"><Link href="/marketplace" className="inline-flex items-center gap-2 rounded-xl bg-primary px-5 py-3 font-semibold text-white hover:bg-primary-hover">Explore marketplace <ArrowRight size={17} aria-hidden="true"/></Link><Link href="/register" className="rounded-xl border border-border bg-white px-5 py-3 font-semibold text-primary hover:bg-[#f9fcf8]">Create an account</Link></div></section>
    <section className="bg-background px-5 py-14 md:px-8 md:py-20"><div className="mx-auto max-w-7xl"><SectionHeading eyebrow="Platform capabilities" title="More workflows are still being completed" body="The backend contains additional APIs, but their complete self-service journeys are not currently available through this public website. They are listed here for clarity, not as an offer of an active public workflow."/><div className="mt-9 grid gap-5 md:grid-cols-3">{backendCapabilities.map(({icon:Icon,title,body})=><article key={title} className="rounded-2xl border border-border bg-white p-6"><span className="grid size-12 place-items-center rounded-xl bg-primary-soft text-primary"><Icon size={23} aria-hidden="true"/></span><h3 className="mt-5 font-bold text-foreground">{title}</h3><p className="mt-2 text-sm leading-6 text-secondary">{body}</p><span className="mt-5 inline-flex rounded-full bg-[#f3f1e8] px-3 py-1 text-xs font-semibold text-accent">Not a complete public workflow</span></article>)}</div></div></section>
  </PublicSite>;
}
