import Link from "next/link";
import Image from "next/image";
import { ArrowRight, BadgeCheck, Boxes, Search, Sprout, Truck, UsersRound } from "lucide-react";
import { PublicSite, SectionHeading } from "@/features/public/components/public-site";
import { FeaturedListings, MarketplaceCallout } from "@/features/public/components/marketplace";

export default function Home() {
  return <PublicSite>
    <section className="relative isolate overflow-hidden bg-[#f3f7ef]">
      <div className="mx-auto grid w-full grid-cols-1 max-w-7xl items-center gap-10 px-5 py-14 md:px-8 md:py-20 lg:grid-cols-[1fr_1.05fr] lg:py-24">
        <div className="relative z-10 w-full min-w-0 max-w-xl"><p className="inline-flex items-center gap-2 rounded-full border border-[#d7e6d2] bg-white/80 px-3 py-1.5 text-xs font-bold uppercase tracking-[.14em] text-[#357348]"><span className="size-2 rounded-full bg-[#6c9e46]"/>A digital marketplace for Sierra Leone</p>
          <h1 className="mt-6 text-4xl font-bold leading-[1.08] tracking-tight text-foreground sm:text-5xl lg:text-6xl">Connecting Farmers to Markets. <span className="text-primary">Growing Sierra Leone Together.</span></h1>
          <p className="mt-6 w-full max-w-lg text-lg leading-8 text-[#5e6d61]">AgriLink SL brings farmers, buyers and agricultural businesses together through one digital marketplace, making agricultural trade more accessible, connected and efficient.</p>
          <div className="mt-8 flex flex-wrap gap-3"><Link href="/marketplace" className="inline-flex items-center gap-2 rounded-xl bg-primary px-5 py-3.5 font-semibold text-white shadow-lg shadow-[#176b3a]/15 hover:bg-primary-hover">Explore Marketplace <ArrowRight size={18} aria-hidden="true"/></Link><Link href="/register" className="rounded-xl border border-border bg-white px-5 py-3.5 font-semibold text-primary hover:bg-[#f9fcf8]">Join AgriLink SL</Link></div>
          <div className="mt-8 flex min-w-0 items-center gap-3 text-sm text-secondary"><BadgeCheck size={18} className="shrink-0 text-primary" aria-hidden="true"/><span className="min-w-0">Explore produce listings with clear prices, quantities and locations</span></div>
        </div>
        <div className="relative mx-auto w-full max-w-[650px]">
          <div className="absolute -inset-5 rounded-[3rem] bg-[#e4eddc] blur-2xl"/>
          <div className="relative aspect-video overflow-hidden rounded-[2rem] border-[8px] border-white bg-[#e7f0dc] shadow-2xl shadow-[#294a31]/15">
            <Image
              src="/fresh-harvest-bright-futures.png"
              alt="A farmer holding a basket of fresh vegetables in a cultivated field"
              fill
              priority
              sizes="(max-width: 1024px) 100vw, 50vw"
              className="object-cover object-center"
            />
          </div>
        </div>
      </div>
    </section>
    <section className="mx-auto max-w-7xl px-5 py-16 md:px-8 md:py-20">
      <div className="flex flex-col justify-between gap-5 sm:flex-row sm:items-end"><SectionHeading eyebrow="The public marketplace" title="Explore produce listed by farmers" body="See current listing information from AgriLink’s public Django marketplace endpoint. The preview reflects the fields and availability returned by the service."/><MarketplaceCallout/></div>
      <FeaturedListings/>
    </section>
    <section className="bg-background py-16 md:py-20">
      <div className="mx-auto max-w-7xl px-5 md:px-8"><SectionHeading eyebrow="Who AgriLink serves" title="A shared space for agricultural trade" body="AgriLink brings different parts of the agricultural community into one marketplace experience."/>
        <div className="mt-9 grid gap-5 md:grid-cols-3">
          {[{icon:Sprout,title:"For farmers",body:"Share produce details such as category, available quantity, unit, price and collection location."},{icon:Search,title:"For buyers",body:"Discover available produce and compare the listing information provided by farmers."},{icon:UsersRound,title:"For agricultural businesses",body:"Create a buyer account and explore public listings. Business-specific workflows are not currently exposed in the public website."}].map(({icon:Icon,title,body})=><article key={title} className="rounded-2xl border border-border bg-white p-6"><span className="grid size-12 place-items-center rounded-xl bg-primary-soft text-primary"><Icon size={23} aria-hidden="true"/></span><h3 className="mt-5 text-lg font-bold text-foreground">{title}</h3><p className="mt-2 text-sm leading-6 text-secondary">{body}</p></article>)}
        </div>
      </div>
    </section>
    <section className="mx-auto max-w-7xl px-5 py-16 md:px-8 md:py-20"><SectionHeading eyebrow="How it works" title="A simple path to marketplace discovery" body="AgriLink supports farmer and buyer accounts and public produce discovery. The public listing detail endpoint does not currently provide ordering or direct seller contact actions."/>
      <ol className="mt-9 grid gap-5 md:grid-cols-3">{[{n:"01",title:"Create an account",body:"Register as a farmer or buyer and complete the available profile onboarding."},{n:"02",title:"List or discover produce",body:"Farmers can provide listing details through authenticated platform workflows; buyers can browse public listings here."},{n:"03",title:"Use supported account features",body:"Sign in for features tied to your account. Ordering and seller contact actions are not available from public listings yet."}].map((step)=><li key={step.n} className="rounded-2xl border border-border bg-white p-6"><span className="text-sm font-bold text-accent">{step.n}</span><h3 className="mt-3 font-bold text-foreground">{step.title}</h3><p className="mt-2 text-sm leading-6 text-secondary">{step.body}</p></li>)}</ol>
    </section>
    <section className="bg-background py-16 md:py-20"><div className="mx-auto max-w-7xl px-5 md:px-8"><SectionHeading eyebrow="Platform services" title="Built around practical marketplace needs" body="The public website focuses on account access and produce discovery. Other platform capabilities are described according to their current implementation status."/><div className="mt-9 grid gap-5 md:grid-cols-3">{[{icon:Boxes,title:"Public produce discovery",body:"Browse listing data returned by the Django marketplace API."},{icon:BadgeCheck,title:"Farmer and buyer access",body:"Use existing registration and profile onboarding for supported account types."},{icon:Truck,title:"Orders and delivery",body:"Backend APIs exist, but complete self-service order and delivery workflows are not currently offered by this public site."}].map(({icon:Icon,title,body})=><article key={title} className="flex gap-4 rounded-2xl border border-border bg-white p-6"><span className="grid size-12 shrink-0 place-items-center rounded-xl bg-primary-soft text-primary"><Icon size={23} aria-hidden="true"/></span><div><h3 className="font-bold text-foreground">{title}</h3><p className="mt-2 text-sm leading-6 text-secondary">{body}</p></div></article>)}</div></div></section>
    <section className="bg-primary px-5 py-14 text-white md:px-8 md:py-16"><div className="mx-auto flex max-w-7xl flex-col items-start justify-between gap-7 sm:flex-row sm:items-center"><div><p className="text-xs font-bold uppercase tracking-[.18em] text-[#e6c77f]">Take the next step</p><h2 className="mt-3 text-3xl font-bold sm:text-4xl">Explore a more connected marketplace.</h2><p className="mt-3 max-w-xl text-white/75">Browse current produce listings or create an AgriLink SL account.</p></div><div className="flex flex-wrap gap-3"><Link href="/marketplace" className="rounded-xl bg-white px-5 py-3 font-semibold text-[#1b6237] hover:bg-[#f1f6ed]">Explore Marketplace</Link><Link href="/register" className="inline-flex items-center gap-2 rounded-xl border border-white/40 px-5 py-3 font-semibold hover:bg-white/10">Join AgriLink SL <ArrowRight size={17} aria-hidden="true"/></Link></div></div></section>
  </PublicSite>;
}
