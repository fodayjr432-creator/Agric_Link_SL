import { PublicSite, PageIntro } from "@/features/public/components/public-site";
import { MarketplaceBrowser } from "@/features/public/components/marketplace";

export const metadata = { title: "Marketplace", description: "Explore current agricultural produce listings on AgriLink SL." };

export default function MarketplacePage() {
  return <PublicSite><section className="bg-background px-5 py-14 md:px-8 md:py-20"><div className="mx-auto max-w-7xl"><PageIntro eyebrow="AgriLink marketplace" title="Discover local produce" description="Browse produce listings and compare the information farmers have shared. Availability is based on the latest listing data returned by the marketplace."/><MarketplaceBrowser/></div></section></PublicSite>;
}
