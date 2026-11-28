"use client";

import Link from "next/link";
import { useEffect, useMemo, useState } from "react";
import { ArrowRight, MapPin, PackageOpen, Search, Sprout } from "lucide-react";
import type { ListingResponse, PublicListing } from "../types";
import { formatSLE, normalizeListings } from "../types";

const EMPTY_LISTINGS: PublicListing[] = [];

export function ListingArtwork({ name }: { name: string }) {
  return <div aria-label={`No product photo supplied for ${name}`} role="img" className="relative grid h-48 place-items-center overflow-hidden bg-[#edf3e7]">
    <div className="absolute -bottom-12 h-32 w-[140%] rotate-[-8deg] rounded-[50%] bg-[#8eb66a]/45" />
    <div className="absolute -bottom-16 left-0 h-32 w-[140%] rotate-[8deg] rounded-[50%] bg-[#5f9a4c]/55" />
    <div className="relative grid size-20 place-items-center rounded-full border border-white/70 bg-white/75 text-[#347347] shadow-sm" aria-hidden="true"><Sprout size={38}/></div>
  </div>;
}

export function ListingCard({ listing }: { listing: PublicListing }) {
  const active = listing.is_active && listing.is_available && Number(listing.quantity_available) > 0;
  return <article className="overflow-hidden rounded-2xl border border-border bg-white shadow-[0_8px_30px_rgba(26,62,36,.05)] transition hover:-translate-y-1 hover:shadow-lg">
    <Link href={`/marketplace/${encodeURIComponent(listing.id)}`} className="block focus-visible:outline-offset-[-3px]">
      <ListingArtwork name={listing.product_name} />
      <div className="p-5">
        <div className="flex items-start justify-between gap-3"><div><p className="text-xs font-semibold uppercase tracking-wide text-[#718074]">{listing.category || "Produce"}</p><h3 className="mt-1.5 text-lg font-bold text-foreground">{listing.product_name}</h3></div><span className={`rounded-full px-2.5 py-1 text-xs font-semibold ${active ? "bg-[#e9f5ec] text-primary" : "bg-[#f1f2f0] text-[#68746b]"}`}>{active ? "Available" : "Unavailable"}</span></div>
        <p className="mt-3 flex items-center gap-1.5 text-sm text-secondary"><MapPin size={15} aria-hidden="true" />{listing.collection_location || "Location not provided"}</p>
        <div className="mt-5 flex items-end justify-between border-t border-[#edf0eb] pt-4"><p className="font-bold text-primary">{formatSLE(listing.price_per_unit)}<span className="ml-1 text-xs font-medium text-[#778278]">/ {listing.unit}</span></p><p className="text-right text-xs text-secondary">{listing.quantity_available} {listing.unit} available</p></div>
      </div>
    </Link>
  </article>;
}

type ListingsState = { listings: PublicListing[]; categories: string[]; locations: string[]; loading: boolean; error: boolean };

function usePublicListings(query: string): ListingsState {
  const [state, setState] = useState<ListingsState>({ listings: EMPTY_LISTINGS, categories: [], locations: [], loading: true, error: false });
  useEffect(() => {
    const controller = new AbortController();
    let current = true;
    const timer = setTimeout(async () => {
      setState((old) => ({ ...old, loading: true, error: false }));
      try {
        // The backend currently applies each supplied filter independently. Fetch its
        // authoritative available set once and combine the supported filters here.
        const response = await fetch("/api/bff/marketplace/listings/", { headers: { Accept: "application/json" }, cache: "no-store", signal: controller.signal });
        if (!response.ok) throw new Error("Marketplace unavailable");
        const listings = normalizeListings(await response.json() as ListingResponse);
        if (!current) return;
        const params = new URLSearchParams(query);
        const search = (params.get("search") ?? "").trim().toLowerCase();
        const category = params.get("category");
        const location = params.get("location")?.toLowerCase();
        const maxPrice = params.get("max_price");
        const available = listings.filter((item) => item.is_active && item.is_available && Number(item.quantity_available) > 0)
          .filter((item) => !search || item.product_name.toLowerCase().includes(search))
          .filter((item) => !category || item.category === category)
          .filter((item) => !location || item.collection_location.toLowerCase() === location)
          .filter((item) => maxPrice === null || Number(item.price_per_unit) <= Number(maxPrice));
        setState(() => ({
          listings: available,
          categories: [...new Set(listings.map((item) => item.category).filter(Boolean))].sort(),
          locations: [...new Set(listings.map((item) => item.collection_location).filter(Boolean))].sort(),
          loading: false,
          error: false,
        }));
      } catch {
        if (current && !controller.signal.aborted) setState((old) => ({ ...old, loading: false, error: true }));
      }
    }, query.startsWith("search=") ? 300 : 0);
    return () => { current = false; clearTimeout(timer); controller.abort(); };
  }, [query]);
  return state;
}

export function FeaturedListings() {
  const { listings, loading, error } = usePublicListings("");
  return <div className="mt-8">
    {loading ? <p className="rounded-xl border border-border bg-[#f8faf7] p-6 text-center text-sm text-secondary" role="status">Loading current listings…</p>
      : error ? <p className="rounded-xl border border-amber-200 bg-amber-50 p-6 text-center text-sm text-[#72521b]" role="status">Marketplace previews are temporarily unavailable. You can still visit the marketplace page.</p>
        : listings.length ? <div className="grid gap-5 sm:grid-cols-2 lg:grid-cols-3">{listings.slice(0, 3).map((listing) => <ListingCard key={listing.id} listing={listing}/>)}</div>
          : <p className="rounded-xl border border-dashed border-[#cbd8ca] bg-[#f8faf7] p-6 text-center text-sm text-secondary">There are no available listings to preview right now.</p>}
  </div>;
}

type ActiveFilter = { field: "search" | "category" | "location" | "max_price"; value: string };

export function MarketplaceBrowser() {
  const [search, setSearch] = useState("");
  const [debouncedSearch, setDebouncedSearch] = useState("");
  const [category, setCategory] = useState("");
  const [location, setLocation] = useState("");
  const [maxPrice, setMaxPrice] = useState("");
  const [maxPriceError, setMaxPriceError] = useState("");
  useEffect(() => {
    const timer = setTimeout(() => setDebouncedSearch(search.trim()), 300);
    return () => clearTimeout(timer);
  }, [search]);
  const query = useMemo(() => {
    const params = new URLSearchParams();
    if (debouncedSearch) params.set("search", debouncedSearch);
    if (category) params.set("category", category);
    if (location) params.set("location", location);
    if (maxPrice && !maxPriceError) params.set("max_price", maxPrice);
    return params.toString();
  }, [debouncedSearch, category, location, maxPrice, maxPriceError]);
  const { listings, categories, locations, loading, error } = usePublicListings(query);

  const validateMaxPrice = (value: string) => {
    if (value === "") return "";
    const number = Number(value);
    if (!Number.isFinite(number) || number < 0) return "Enter a valid non-negative amount";
    return "";
  };
  const updateMaxPrice = (value: string) => {
    setMaxPrice(value);
    setMaxPriceError(validateMaxPrice(value));
  };
  const clearAll = () => {
    setSearch("");
    setDebouncedSearch("");
    setCategory("");
    setLocation("");
    setMaxPrice("");
    setMaxPriceError("");
  };
  const activeFilters: ActiveFilter[] = [];
  if (debouncedSearch) activeFilters.push({ field: "search", value: debouncedSearch });
  if (category) activeFilters.push({ field: "category", value: category });
  if (location) activeFilters.push({ field: "location", value: location });
  if (maxPrice && !maxPriceError) activeFilters.push({ field: "max_price", value: maxPrice });

  return <>
    <div className="mx-auto mt-11 grid max-w-4xl gap-3 rounded-2xl border border-border bg-white p-4 shadow-sm sm:grid-cols-2 lg:grid-cols-4">
      <label className="relative"><span className="sr-only">Search by product name</span><Search size={17} className="absolute left-3 top-1/2 -translate-y-1/2 text-secondary" aria-hidden="true" /><input value={search} onChange={(event) => setSearch(event.target.value)} placeholder="Search product name" className="h-11 w-full rounded-lg border border-border bg-white pl-10 pr-3 text-sm outline-none focus:border-primary focus:ring-2 focus:ring-primary/20" /></label>
      <label><span className="sr-only">Filter by category</span><select value={category} onChange={(event) => setCategory(event.target.value)} className="h-11 w-full rounded-lg border border-border bg-white px-3 text-sm text-foreground outline-none focus:border-primary focus:ring-2 focus:ring-primary/20"><option value="">All categories</option>{categories.map((value) => <option key={value}>{value}</option>)}</select></label>
      <label><span className="sr-only">Filter by location</span><select value={location} onChange={(event) => setLocation(event.target.value)} className="h-11 w-full rounded-lg border border-border bg-white px-3 text-sm text-foreground outline-none focus:border-primary focus:ring-2 focus:ring-primary/20"><option value="">All locations</option>{locations.map((value) => <option key={value}>{value}</option>)}</select></label>
      <label><span className="sr-only">Maximum price in SLE</span><input type="number" min="0" step="0.01" value={maxPrice} onChange={(event) => updateMaxPrice(event.target.value)} placeholder="Max price (SLE)" className="h-11 w-full rounded-lg border border-border bg-white px-3 text-sm outline-none focus:border-primary focus:ring-2 focus:ring-primary/20" />{maxPriceError && <span className="mt-1 block text-xs text-destructive">{maxPriceError}</span>}</label>
    </div>
    {activeFilters.length > 0 && <div className="mx-auto mt-3 flex max-w-4xl flex-wrap items-center gap-2">
      {activeFilters.map((chip) => <button key={chip.field} type="button" onClick={() => {
        if (chip.field === "search") { setSearch(""); setDebouncedSearch(""); }
        if (chip.field === "category") setCategory("");
        if (chip.field === "location") setLocation("");
        if (chip.field === "max_price") { setMaxPrice(""); setMaxPriceError(""); }
      }} className="inline-flex items-center gap-1 rounded-full bg-primary-soft px-3 py-1 text-xs font-semibold text-primary hover:bg-primary/10">{chip.field === "max_price" ? `Max ${formatSLE(chip.value)}` : chip.value} ×</button>)}
      <button type="button" onClick={clearAll} className="text-xs font-semibold text-primary hover:underline">Clear all</button>
    </div>}
    <p className="mx-auto mt-3 max-w-4xl text-xs text-secondary">Filters combine. The API supports search, category, location and maximum price together.</p>
    <p className="mx-auto mt-4 max-w-6xl text-sm text-secondary" aria-live="polite">{loading ? "Loading listings…" : error ? "We couldn’t load marketplace listings right now." : `${listings.length} ${listings.length === 1 ? "listing" : "listings"} available`}</p>
    {loading ? <div className="mx-auto mt-5 grid max-w-6xl gap-5 sm:grid-cols-2 lg:grid-cols-3" aria-hidden="true">{[0,1,2].map((item)=><div key={item} className="h-80 animate-pulse rounded-2xl border border-border bg-white" />)}</div>
      : error ? <div className="mx-auto mt-6 max-w-3xl rounded-2xl border border-amber-200 bg-amber-50 p-8 text-center"><PackageOpen className="mx-auto text-amber-700"/><h2 className="mt-3 font-semibold">Marketplace data is temporarily unavailable</h2><p className="mt-2 text-sm text-secondary">Please try again later. Listings are shown only when the service returns current availability.</p></div>
        : listings.length ? <div className="mx-auto mt-5 grid max-w-6xl gap-5 sm:grid-cols-2 lg:grid-cols-3">{listings.map((listing) => <ListingCard key={listing.id} listing={listing}/>)}</div>
          : <div className="mx-auto mt-6 max-w-3xl rounded-2xl border border-dashed border-border bg-background p-10 text-center"><PackageOpen className="mx-auto text-secondary"/><h2 className="mt-3 font-semibold">No available produce matches</h2><p className="mt-2 text-sm text-secondary">Try a different search or adjust your filters.</p><button type="button" onClick={clearAll} className="mt-4 rounded-lg px-3 py-2 text-sm font-semibold text-primary hover:bg-primary-soft">Clear filters</button></div>}
  </>;
}

export function MarketplaceCallout() {
  return <Link href="/marketplace" className="inline-flex items-center gap-2 font-semibold text-primary hover:underline">View all listings <ArrowRight size={17} aria-hidden="true"/></Link>;
}
