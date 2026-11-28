import Link from "next/link";
import { ArrowRight, Eye, Handshake, Leaf, Target } from "lucide-react";
import { PageIntro, PublicSite, SectionHeading } from "@/features/public/components/public-site";

export const metadata = { title: "About us", description: "Learn about AgriLink SL's agricultural marketplace." };

const principles = [
  { icon: Target, title: "Our mission", body: "Make agricultural produce easier to discover by giving farmers and buyers a shared digital marketplace for listing information." },
  { icon: Eye, title: "Our vision", body: "A more connected agricultural trade experience in Sierra Leone, supported by accessible product information and digital tools." },
  { icon: Handshake, title: "Our approach", body: "Build around the needs of farmers, individual buyers and agricultural businesses, with platform capabilities described honestly as they become available." },
];

export default function AboutPage() {
  return <PublicSite>
    <section className="bg-background px-5 py-16 md:px-8 md:py-24">
      <PageIntro eyebrow="About AgriLink SL" title="A digital marketplace for stronger agricultural connections" description="AgriLink SL is being built to connect farmers, buyers and agricultural businesses in Sierra Leone through shared produce listings and marketplace discovery."/>
    </section>
    <section className="mx-auto grid max-w-7xl gap-10 px-5 py-14 md:grid-cols-2 md:px-8 md:py-20">
      <div><p className="text-xs font-bold uppercase tracking-[.18em] text-accent">The opportunity</p><h2 className="mt-3 text-3xl font-bold tracking-tight text-foreground">Make discovery clearer for both sides of the market</h2></div>
      <div className="space-y-4 text-base leading-7 text-secondary"><p>Farmers need ways to share what they have available, while buyers need useful details to decide what to explore. When this information is difficult to find in one place, making a connection can take extra effort.</p><p>AgriLink’s public marketplace is designed to bring listing details such as produce name, quantity, unit, price and collection location into a shared digital experience. This page describes the platform’s purpose; it does not claim market-wide results or measured impact.</p></div>
    </section>
    <section className="bg-background px-5 py-14 md:px-8 md:py-20"><div className="mx-auto max-w-7xl"><SectionHeading eyebrow="Purpose and principles" title="Designed around useful connections" body="The platform’s direction is grounded in making produce information easier to share and find."/><div className="mt-9 grid gap-5 md:grid-cols-3">{principles.map(({icon:Icon,title,body})=><article key={title} className="rounded-2xl border border-border bg-white p-6"><span className="grid size-12 place-items-center rounded-xl bg-primary-soft text-primary"><Icon size={23} aria-hidden="true"/></span><h3 className="mt-5 text-lg font-bold text-foreground">{title}</h3><p className="mt-2 text-sm leading-6 text-secondary">{body}</p></article>)}</div></div></section>
    <section className="mx-auto max-w-7xl px-5 py-14 md:px-8 md:py-20"><div className="grid gap-10 md:grid-cols-2"><div><SectionHeading eyebrow="For the agricultural community" title="Information that helps people take the next step" body="Farmers can share produce details. Buyers, including agricultural businesses, can browse the public listing information available through the marketplace."/></div><div className="rounded-2xl border border-border bg-white p-7"><div className="flex gap-4"><span className="grid size-12 shrink-0 place-items-center rounded-xl bg-primary-soft text-primary"><Leaf size={23} aria-hidden="true"/></span><div><h3 className="font-bold text-foreground">A digital starting point</h3><p className="mt-2 text-sm leading-6 text-secondary">AgriLink supports account registration and public marketplace browsing. Ordering, direct seller contact and other account workflows depend on features that are not currently exposed in the public website.</p></div></div></div></div></section>
    <section className="bg-primary px-5 py-12 text-white md:px-8"><div className="mx-auto flex max-w-7xl flex-col justify-between gap-5 sm:flex-row sm:items-center"><div><h2 className="text-2xl font-bold">See what’s listed</h2><p className="mt-2 text-sm text-white/75">Explore the public marketplace or create a farmer or buyer account.</p></div><Link href="/marketplace" className="inline-flex items-center gap-2 font-semibold">Explore marketplace <ArrowRight size={17} aria-hidden="true"/></Link></div></section>
  </PublicSite>;
}
