import Link from "next/link";
import { notFound } from "next/navigation";
import { ArrowLeft, MapPin, PackageOpen } from "lucide-react";
import { PublicSite } from "@/features/public/components/public-site";
import { PurchaseListingPanel } from "@/features/buyer/components/purchase-listing-panel";
import { ListingArtwork } from "@/features/public/components/marketplace";
import type { PublicListing } from "@/features/public/types";
import { formatSLE } from "@/features/public/types";
import { requestDjango } from "@/lib/api/django";

export const metadata = { title: "Produce details", description: "View produce listing details on AgriLink SL." };

export default async function ListingDetailPage({ params }: { params: Promise<{ listingId: string }> }) {
  const { listingId } = await params;
  if (!/^[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$/i.test(listingId)) notFound();
  let listing: PublicListing;
  try { listing = await requestDjango<PublicListing>(`/marketplace/listings/${encodeURIComponent(listingId)}/`); }
  catch (error) {
    const status = (error as { status?: number }).status;
    if (status === 404) notFound();
    return <PublicSite><section className="mx-auto max-w-3xl px-5 py-24 text-center"><PackageOpen className="mx-auto text-[#63876a]" size={32}/><h1 className="mt-4 text-2xl font-bold text-foreground">Listing details are unavailable</h1><p className="mt-2 text-secondary">The marketplace could not load this listing right now. Please try again later.</p><Link href="/marketplace" className="mt-6 inline-flex items-center gap-2 font-semibold text-primary"><ArrowLeft size={17}/> Back to marketplace</Link></section></PublicSite>;
  }
  const available = listing.is_active && listing.is_available && Number(listing.quantity_available) > 0;
  return <PublicSite><section className="bg-background px-5 py-10 md:px-8 md:py-16"><div className="mx-auto max-w-5xl"><Link href="/marketplace" className="inline-flex items-center gap-2 text-sm font-semibold text-primary"><ArrowLeft size={17} aria-hidden="true"/> Back to marketplace</Link><article className="mt-6 grid overflow-hidden rounded-3xl border border-border bg-white shadow-sm md:grid-cols-2"><ListingArtwork name={listing.product_name}/><div className="p-7 md:p-9"><p className="text-xs font-bold uppercase tracking-[.15em] text-accent">{listing.category || "Produce"}</p><div className="mt-3 flex items-start justify-between gap-3"><h1 className="text-3xl font-bold tracking-tight text-foreground">{listing.product_name}</h1><span className={`shrink-0 rounded-full px-3 py-1 text-xs font-semibold ${available ? "bg-[#e9f5ec] text-primary" : "bg-[#f1f2f0] text-[#68746b]"}`}>{available ? "Available" : "Unavailable"}</span></div><p className="mt-5 text-2xl font-bold text-primary">{formatSLE(listing.price_per_unit)} <span className="text-sm font-medium text-[#6e796f]">per {listing.unit}</span></p><div className="mt-5 flex items-center gap-2 text-sm text-secondary"><MapPin size={17} aria-hidden="true"/>{listing.collection_location || "Location not provided"}</div><p className="mt-3 text-sm text-secondary">Quantity listed: <strong className="text-foreground">{listing.quantity_available} {listing.unit}</strong></p>{listing.description && <div className="mt-6 border-t border-[#edf0eb] pt-5"><h2 className="font-semibold text-foreground">About this listing</h2><p className="mt-2 whitespace-pre-wrap text-sm leading-6 text-secondary">{listing.description}</p></div>}{(listing.farmer?.full_name || listing.farmer?.username) && <p className="mt-5 text-sm text-secondary">Listed by <strong className="text-foreground">{listing.farmer.full_name || listing.farmer.username}</strong>{listing.farmer?.district ? ` · ${listing.farmer.district}` : ""}</p>}</div></article>{available && <PurchaseListingPanel listingId={listing.id} quantityAvailable={Number(listing.quantity_available)} unit={listing.unit} />}<div className="mt-6 rounded-2xl border border-border bg-white p-6 sm:flex sm:items-center sm:justify-between"><div><h2 className="font-bold text-foreground">Access your AgriLink account</h2><p className="mt-1 text-sm text-secondary">Sign in or register to use supported account features.</p></div><div className="mt-4 flex gap-3 sm:mt-0"><Link href="/login" className="rounded-lg px-3 py-2 font-semibold text-primary hover:bg-[#f1f7f0]">Sign in</Link><Link href="/register" className="rounded-lg bg-primary px-4 py-2 font-semibold text-white hover:bg-primary-hover">Create account</Link></div></div></div></section></PublicSite>;
}
